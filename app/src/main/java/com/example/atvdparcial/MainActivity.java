package com.example.atvdparcial;

// Imports do Android SDK
import android.Manifest;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.Build;
import android.os.Bundle;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.text.Editable;
import android.text.InputType;
import android.text.TextWatcher;
import android.view.View;
import android.view.ViewGroup;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.TextView;

// Imports do AndroidX
import androidx.activity.EdgeToEdge;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.appcompat.app.AppCompatActivity;
import androidx.core.content.ContextCompat;
import androidx.core.graphics.Insets;
import androidx.core.view.ViewCompat;
import androidx.core.view.WindowInsetsCompat;

// Imports do Material Design 3
import com.google.android.material.button.MaterialButtonToggleGroup;
import com.google.android.material.dialog.MaterialAlertDialogBuilder;
import com.google.android.material.floatingactionbutton.FloatingActionButton;
import com.google.android.material.materialswitch.MaterialSwitch;
import com.google.android.material.progressindicator.CircularProgressIndicator;
import com.google.android.material.snackbar.Snackbar;
import com.google.android.material.textfield.TextInputEditText;
import com.google.android.material.textfield.TextInputLayout;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * MainActivity - Tela principal do aplicativo Water Shake.
 *
 * Implementa SensorEventListener para detectar movimentos de "shake"
 * via acelerômetro. Suporta dois modos de registro:
 *
 * - MODO COPO: cada shake = 200ml (valor fixo).
 * - MODO GARRAFA: cada shake = tamanho da garrafa definido pelo usuário.
 *
 * Também suporta dois modos de operação:
 * - MODO DIRETO (serviço OFF): sensor monitorado pela Activity, registro automático.
 * - MODO CONTÍNUO (serviço ON): Foreground Service, pergunta via notificação.
 */
public class MainActivity extends AppCompatActivity implements SensorEventListener {

    // ==================== SENSOR ====================

    private SensorManager sensorManager;
    private Sensor accelerometer;
    private long lastShakeTime = 0;

    // ==================== PERSISTÊNCIA ====================

    private SharedPreferences prefs;

    // ==================== COMPONENTES DA UI ====================

    private CircularProgressIndicator progressIndicator;
    private TextView tvCurrentMl;
    private TextView tvGoal;
    private TextView tvPercentage;
    private TextView tvLastUpdate;
    private TextView tvGlasses;
    private TextView tvInstruction;
    private FloatingActionButton fabReset;
    private MaterialSwitch switchBackground;
    private MaterialButtonToggleGroup toggleMode;
    private TextInputLayout tilBottleSize;
    private TextInputEditText etBottleSize;

    // ==================== ESTADO ====================

    private int currentMl = 0;

    // ==================== PERMISSÃO ====================

    /**
     * Launcher para solicitar POST_NOTIFICATIONS (API 33+).
     */
    private final ActivityResultLauncher<String> notificationPermissionLauncher =
            registerForActivityResult(
                    new ActivityResultContracts.RequestPermission(),
                    isGranted -> {
                        if (isGranted) {
                            enableService();
                        } else {
                            switchBackground.setChecked(false);
                            Snackbar.make(findViewById(R.id.main),
                                    R.string.notification_permission_denied,
                                    Snackbar.LENGTH_LONG).show();
                        }
                    });

    // ==================== LISTENER DE PREFERÊNCIAS ====================

    /**
     * Listener que observa mudanças no SharedPreferences.
     * Quando o consumo de água é alterado (ex: via notificação em segundo plano),
     * atualiza a UI automaticamente em tempo real.
     *
     * Mais confiável que BroadcastReceiver para comunicação dentro do mesmo processo.
     */
    private final SharedPreferences.OnSharedPreferenceChangeListener prefsListener =
            (sharedPreferences, key) -> {
                if (WaterConstants.KEY_CURRENT_ML.equals(key)
                        || WaterConstants.KEY_DAILY_GOAL.equals(key)) {
                    currentMl = sharedPreferences.getInt(WaterConstants.KEY_CURRENT_ML, 0);
                    updateUI();
                }
            };

    // ==================== CICLO DE VIDA ====================

    @Override
    protected void onCreate(Bundle savedInstanceState) {
        super.onCreate(savedInstanceState);
        EdgeToEdge.enable(this);
        setContentView(R.layout.activity_main);

        ViewCompat.setOnApplyWindowInsetsListener(findViewById(R.id.main), (v, insets) -> {
            Insets systemBars = insets.getInsets(WindowInsetsCompat.Type.systemBars());
            v.setPadding(systemBars.left, systemBars.top, systemBars.right, systemBars.bottom);
            return insets;
        });

        initViews();
        initSensor();
        initPreferences();
        loadProgress();
        setupListeners();
        restoreServiceState();
        restoreModeState();
    }

    @Override
    protected void onResume() {
        super.onResume();
        loadProgress();

        if (!isServiceEnabled() && sensorManager != null && accelerometer != null) {
            sensorManager.registerListener(this, accelerometer, SensorManager.SENSOR_DELAY_UI);
        }

        // Observar mudanças no SharedPreferences (atualiza UI em tempo real)
        prefs.registerOnSharedPreferenceChangeListener(prefsListener);
    }

    @Override
    protected void onPause() {
        super.onPause();
        if (sensorManager != null) {
            sensorManager.unregisterListener(this);
        }
        prefs.unregisterOnSharedPreferenceChangeListener(prefsListener);
    }

    // ==================== INICIALIZAÇÃO ====================

    private void initViews() {
        progressIndicator = findViewById(R.id.progressIndicator);
        tvCurrentMl = findViewById(R.id.tvCurrentMl);
        tvGoal = findViewById(R.id.tvGoal);
        tvPercentage = findViewById(R.id.tvPercentage);
        tvLastUpdate = findViewById(R.id.tvLastUpdate);
        tvGlasses = findViewById(R.id.tvGlasses);
        tvInstruction = findViewById(R.id.tvInstruction);
        fabReset = findViewById(R.id.fabReset);
        switchBackground = findViewById(R.id.switchBackground);
        toggleMode = findViewById(R.id.toggleMode);
        tilBottleSize = findViewById(R.id.tilBottleSize);
        etBottleSize = findViewById(R.id.etBottleSize);

    }

    private void initSensor() {
        sensorManager = (SensorManager) getSystemService(Context.SENSOR_SERVICE);
        if (sensorManager != null) {
            accelerometer = sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
        }
    }

    private void initPreferences() {
        prefs = getSharedPreferences(WaterConstants.PREFS_NAME, MODE_PRIVATE);
    }

    private void loadProgress() {
        String today = getTodayDate();
        String lastDate = prefs.getString(WaterConstants.KEY_LAST_DATE, "");

        if (!today.equals(lastDate)) {
            currentMl = 0;
            saveProgress();
        } else {
            currentMl = prefs.getInt(WaterConstants.KEY_CURRENT_ML, 0);
        }
        updateUI();
    }

    /**
     * Configura todos os listeners de interação:
     * - FAB reset
     * - Switch modo contínuo
     * - Toggle copo/garrafa
     * - Input tamanho da garrafa
     */
    private void setupListeners() {
        // FAB reset
        fabReset.setOnClickListener(v -> {
            new MaterialAlertDialogBuilder(this)
                    .setTitle(R.string.reset_title)
                    .setMessage(R.string.reset_message)
                    .setPositiveButton(R.string.yes, (dialog, which) -> {
                        currentMl = 0;
                        saveProgress();
                        updateUI();
                        Snackbar.make(v, R.string.progress_reset, Snackbar.LENGTH_SHORT).show();
                    })
                    .setNegativeButton(R.string.no, null)
                    .show();
        });

        // Switch modo contínuo
        switchBackground.setOnCheckedChangeListener((buttonView, isChecked) -> {
            if (isChecked) {
                requestNotificationPermissionAndStart();
            } else {
                disableService();
            }
        });

        // Toggle copo/garrafa
        toggleMode.addOnButtonCheckedListener((group, checkedId, isChecked) -> {
            if (!isChecked) return; // Ignorar evento de "uncheck"

            if (checkedId == R.id.btnModeBottle) {
                // Modo garrafa selecionado
                prefs.edit().putString(WaterConstants.KEY_MODE, WaterConstants.MODE_BOTTLE).apply();
                tilBottleSize.setVisibility(View.VISIBLE);
                // Carregar tamanho salvo
                int savedSize = prefs.getInt(WaterConstants.KEY_BOTTLE_SIZE,
                        WaterConstants.DEFAULT_BOTTLE_SIZE);
                etBottleSize.setText(String.valueOf(savedSize));
            } else {
                // Modo copo selecionado
                prefs.edit().putString(WaterConstants.KEY_MODE, WaterConstants.MODE_CUP).apply();
                tilBottleSize.setVisibility(View.GONE);
            }
            updateUI();
        });

        // Meta diária (clique no texto da meta)
        tvGoal.setOnClickListener(v -> showGoalDialog());

        // Input tamanho da garrafa - salva ao digitar
        etBottleSize.addTextChangedListener(new TextWatcher() {
            @Override
            public void beforeTextChanged(CharSequence s, int start, int count, int after) {}

            @Override
            public void onTextChanged(CharSequence s, int start, int before, int count) {}

            @Override
            public void afterTextChanged(Editable s) {
                String text = s.toString().trim();
                if (!text.isEmpty()) {
                    try {
                        int size = Integer.parseInt(text);
                        // Limitar entre 50ml e 5000ml
                        if (size >= 50 && size <= 5000) {
                            prefs.edit().putInt(WaterConstants.KEY_BOTTLE_SIZE, size).apply();
                            updateUI();
                        }
                    } catch (NumberFormatException e) {
                        // Input inválido - ignorar
                    }
                }
            }
        });
    }

    /**
     * Restaura o estado do switch de serviço.
     */
    private void restoreServiceState() {
        boolean serviceEnabled = isServiceEnabled();
        switchBackground.setChecked(serviceEnabled);
        if (serviceEnabled) {
            startWaterShakeService();
        }
    }

    /**
     * Restaura o estado do toggle copo/garrafa e o tamanho da garrafa.
     */
    private void restoreModeState() {
        String mode = prefs.getString(WaterConstants.KEY_MODE, WaterConstants.MODE_CUP);

        if (WaterConstants.MODE_BOTTLE.equals(mode)) {
            toggleMode.check(R.id.btnModeBottle);
            tilBottleSize.setVisibility(View.VISIBLE);
            int savedSize = prefs.getInt(WaterConstants.KEY_BOTTLE_SIZE,
                    WaterConstants.DEFAULT_BOTTLE_SIZE);
            etBottleSize.setText(String.valueOf(savedSize));
        } else {
            toggleMode.check(R.id.btnModeCup);
            tilBottleSize.setVisibility(View.GONE);
        }
    }

    // ==================== CONTROLE DO SERVIÇO ====================

    private void requestNotificationPermissionAndStart() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU) {
            if (ContextCompat.checkSelfPermission(this,
                    Manifest.permission.POST_NOTIFICATIONS)
                    != PackageManager.PERMISSION_GRANTED) {
                notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS);
                return;
            }
        }
        enableService();
    }

    private void enableService() {
        prefs.edit().putBoolean(WaterConstants.KEY_SERVICE_ENABLED, true).apply();
        if (sensorManager != null) {
            sensorManager.unregisterListener(this);
        }
        startWaterShakeService();
        Snackbar.make(findViewById(R.id.main),
                R.string.service_enabled, Snackbar.LENGTH_SHORT).show();
    }

    private void disableService() {
        prefs.edit().putBoolean(WaterConstants.KEY_SERVICE_ENABLED, false).apply();
        stopService(new Intent(this, WaterShakeService.class));
        if (sensorManager != null && accelerometer != null) {
            sensorManager.registerListener(this, accelerometer, SensorManager.SENSOR_DELAY_UI);
        }
        Snackbar.make(findViewById(R.id.main),
                R.string.service_disabled, Snackbar.LENGTH_SHORT).show();
    }

    private void startWaterShakeService() {
        startForegroundService(new Intent(this, WaterShakeService.class));
    }

    private boolean isServiceEnabled() {
        return prefs.getBoolean(WaterConstants.KEY_SERVICE_ENABLED, false);
    }

    // ==================== PERSISTÊNCIA ====================

    private void saveProgress() {
        SimpleDateFormat timeFmt = new SimpleDateFormat("HH:mm", Locale.getDefault());
        prefs.edit()
                .putInt(WaterConstants.KEY_CURRENT_ML, currentMl)
                .putString(WaterConstants.KEY_LAST_DATE, getTodayDate())
                .putString(WaterConstants.KEY_LAST_TIME, timeFmt.format(new Date()))
                .apply();
    }

    // ==================== ATUALIZAÇÃO DA UI ====================

    /**
     * Atualiza todos os componentes visuais com base no estado atual
     * e no modo de registro selecionado (copo ou garrafa).
     */
    private void updateUI() {
        int amount = WaterConstants.getRegistrationAmount(prefs);
        boolean isBottleMode = WaterConstants.MODE_BOTTLE.equals(
                prefs.getString(WaterConstants.KEY_MODE, WaterConstants.MODE_CUP));

        // Meta diária
        int dailyGoal = WaterConstants.getDailyGoal(prefs);

        // Progresso circular
        progressIndicator.setMax(dailyGoal);
        int progressValue = Math.min(currentMl, dailyGoal);
        progressIndicator.setProgress(progressValue, true);

        // Consumo atual em ml
        tvCurrentMl.setText(String.valueOf(currentMl));
        tvGoal.setText(getString(R.string.goal_format, dailyGoal));

        // Porcentagem
        int percentage = (int) ((currentMl / (float) dailyGoal) * 100);
        tvPercentage.setText(getString(R.string.percentage_format, Math.min(percentage, 100)));

        // Unidades consumidas (copos ou garrafas)
        if (isBottleMode && amount > 0) {
            int bottles = currentMl / amount;
            tvGlasses.setText(getString(R.string.bottles_format, bottles));
        } else {
            int glasses = currentMl / WaterConstants.ML_PER_SHAKE;
            tvGlasses.setText(getString(R.string.glasses_format, glasses));
        }

        // Texto de instrução dinâmico
        if (isBottleMode) {
            tvInstruction.setText(getString(R.string.instruction_bottle, amount));
        } else {
            tvInstruction.setText(getString(R.string.instruction_cup));
        }

        // Último registro
        if (currentMl > 0) {
            String lastTime = prefs.getString(WaterConstants.KEY_LAST_TIME, "--:--");
            tvLastUpdate.setText(lastTime);
        } else {
            tvLastUpdate.setText(getString(R.string.no_record));
        }
    }

    // ==================== DETECÇÃO DE SHAKE ====================

    @Override
    public void onSensorChanged(SensorEvent event) {
        if (event.sensor.getType() != Sensor.TYPE_ACCELEROMETER) return;

        float x = event.values[0];
        float y = event.values[1];
        float z = event.values[2];

        double acceleration = Math.sqrt(x * x + y * y + z * z);
        long now = System.currentTimeMillis();

        if (acceleration > WaterConstants.SHAKE_THRESHOLD
                && (now - lastShakeTime) > WaterConstants.SHAKE_COOLDOWN_MS) {
            lastShakeTime = now;
            onShakeDetected();
        }
    }

    @Override
    public void onAccuracyChanged(Sensor sensor, int accuracy) {}

    /**
     * Shake detectado no modo direto.
     * Usa getRegistrationAmount() para registrar a quantidade correta
     * (200ml no modo copo, ou o tamanho da garrafa no modo garrafa).
     */
    private void onShakeDetected() {
        int amount = WaterConstants.getRegistrationAmount(prefs);
        currentMl += amount;
        saveProgress();
        updateUI();
        vibrateDevice();

        String message = currentMl >= WaterConstants.getDailyGoal(prefs)
                ? getString(R.string.goal_reached)
                : getString(R.string.water_added, amount);

        Snackbar.make(findViewById(R.id.main), message, Snackbar.LENGTH_SHORT).show();
    }

    /**
     * Exibe diálogo para o usuário definir sua meta diária de água (em ml).
     */
    private void showGoalDialog() {
        final EditText input = new EditText(this);
        input.setInputType(InputType.TYPE_CLASS_NUMBER);
        input.setHint(R.string.goal_dialog_hint);
        input.setText(String.valueOf(WaterConstants.getDailyGoal(prefs)));
        input.selectAll();

        FrameLayout container = new FrameLayout(this);
        FrameLayout.LayoutParams params = new FrameLayout.LayoutParams(
                ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT);
        int margin = (int) (24 * getResources().getDisplayMetrics().density);
        params.setMargins(margin, 0, margin, 0);
        input.setLayoutParams(params);
        container.addView(input);

        new MaterialAlertDialogBuilder(this)
                .setTitle(R.string.goal_dialog_title)
                .setMessage(R.string.goal_dialog_message)
                .setView(container)
                .setPositiveButton(R.string.save, (dialog, which) -> {
                    String text = input.getText().toString().trim();
                    if (!text.isEmpty()) {
                        try {
                            int goal = Integer.parseInt(text);
                            if (goal >= 500 && goal <= 10000) {
                                prefs.edit().putInt(WaterConstants.KEY_DAILY_GOAL, goal).apply();
                                Snackbar.make(findViewById(R.id.main),
                                        getString(R.string.goal_updated, goal),
                                        Snackbar.LENGTH_SHORT).show();
                            }
                        } catch (NumberFormatException e) {
                            // Ignorar input inválido
                        }
                    }
                })
                .setNegativeButton(R.string.cancel, null)
                .show();
    }

    private void vibrateDevice() {
        Vibrator vibrator = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
        if (vibrator != null && vibrator.hasVibrator()) {
            vibrator.vibrate(
                    VibrationEffect.createOneShot(200, VibrationEffect.DEFAULT_AMPLITUDE));
        }
    }

    // ==================== UTILITÁRIOS ====================

    private String getTodayDate() {
        SimpleDateFormat sdf = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault());
        return sdf.format(new Date());
    }
}
