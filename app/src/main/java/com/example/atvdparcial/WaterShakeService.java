package com.example.atvdparcial;

import android.app.Notification;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.app.PendingIntent;
import android.app.Service;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.os.IBinder;
import android.os.VibrationEffect;
import android.os.Vibrator;

import androidx.annotation.Nullable;
import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * WaterShakeService - Serviço em primeiro plano (Foreground Service) para
 * detecção de shake via acelerômetro mesmo com o aplicativo em segundo plano.
 *
 * Funcionamento:
 * 1. Roda como Foreground Service com notificação persistente mostrando o progresso.
 * 2. Escuta o acelerômetro continuamente usando SensorEventListener.
 * 3. Ao detectar um shake válido (aceleração > threshold + cooldown respeitado):
 *    - Vibra o dispositivo como feedback tátil.
 *    - Exibe uma notificação interativa perguntando: "Quer registrar um copo de água?"
 *    - Se o usuário clicar: o NotificationActionReceiver registra +200ml.
 *    - Se o usuário ignorar/limpar: nada acontece.
 *
 * Ciclo de vida:
 * - onCreate(): Cria canais de notificação e inicializa o sensor.
 * - onStartCommand(): Inicia o foreground service e registra o listener do sensor.
 * - onDestroy(): Desregistra o listener do sensor.
 *
 * O serviço usa START_STICKY para ser reiniciado pelo sistema se for encerrado.
 */
public class WaterShakeService extends Service implements SensorEventListener {

    /** Gerenciador de sensores do Android */
    private SensorManager sensorManager;

    /** Referência ao sensor de acelerômetro */
    private Sensor accelerometer;

    /** Timestamp do último shake detectado (para controle de cooldown) */
    private long lastShakeTime = 0;

    // ==================== CICLO DE VIDA DO SERVIÇO ====================

    /**
     * Chamado quando o serviço é criado pela primeira vez.
     * Inicializa os canais de notificação (obrigatório para API 26+)
     * e obtém referência ao acelerômetro.
     */
    @Override
    public void onCreate() {
        super.onCreate();
        createNotificationChannels();
        initSensor();
    }

    /**
     * Chamado quando o serviço recebe um comando de início.
     * Inicia o serviço em primeiro plano com uma notificação persistente
     * e registra o listener do acelerômetro.
     *
     * @return START_STICKY para que o sistema reinicie o serviço se ele for encerrado
     */
    @Override
    public int onStartCommand(Intent intent, int flags, int startId) {
        // Iniciar como Foreground Service com notificação persistente
        startForeground(WaterConstants.NOTIFICATION_ID_SERVICE, createOngoingNotification());

        // Registrar o listener do acelerômetro
        if (sensorManager != null && accelerometer != null) {
            sensorManager.registerListener(
                    this, accelerometer, SensorManager.SENSOR_DELAY_UI);
        }

        return START_STICKY;
    }

    /**
     * Chamado quando o serviço é destruído.
     * Desregistra o listener do sensor para liberar recursos.
     */
    @Override
    public void onDestroy() {
        if (sensorManager != null) {
            sensorManager.unregisterListener(this);
        }
        super.onDestroy();
    }

    /**
     * Este serviço não suporta binding (comunicação direta com Activities).
     * Toda comunicação é feita via SharedPreferences e Broadcasts.
     */
    @Nullable
    @Override
    public IBinder onBind(Intent intent) {
        return null;
    }

    // ==================== INICIALIZAÇÃO ====================

    /**
     * Cria os canais de notificação (obrigatório para Android 8.0+).
     *
     * Canal 1 - Serviço (IMPORTANCE_LOW):
     *   Notificação silenciosa e persistente mostrando que o monitoramento está ativo.
     *
     * Canal 2 - Detecção de shake (IMPORTANCE_HIGH):
     *   Notificação sonora perguntando se o usuário quer registrar água.
     */
    private void createNotificationChannels() {
        NotificationManager manager = getSystemService(NotificationManager.class);

        // Canal do serviço - baixa importância (silencioso, sem popup)
        NotificationChannel serviceChannel = new NotificationChannel(
                WaterConstants.CHANNEL_ID_SERVICE,
                "Monitoramento ativo",
                NotificationManager.IMPORTANCE_LOW
        );
        serviceChannel.setDescription(
                "Notificação permanente indicando que a detecção de agitação está ativa");
        manager.createNotificationChannel(serviceChannel);

        // Canal de shake - sem som, apenas visual
        NotificationChannel shakeChannel = new NotificationChannel(
                WaterConstants.CHANNEL_ID_SHAKE,
                "Detecção de agitação",
                NotificationManager.IMPORTANCE_LOW
        );
        shakeChannel.setDescription(
                "Notificações quando uma agitação é detectada, perguntando se deseja registrar água");
        shakeChannel.setSound(null, null);
        manager.createNotificationChannel(shakeChannel);
    }

    /**
     * Inicializa o SensorManager e obtém referência ao acelerômetro.
     */
    private void initSensor() {
        sensorManager = (SensorManager) getSystemService(Context.SENSOR_SERVICE);
        if (sensorManager != null) {
            accelerometer = sensorManager.getDefaultSensor(Sensor.TYPE_ACCELEROMETER);
        }
    }

    // ==================== NOTIFICAÇÕES ====================

    /**
     * Cria a notificação persistente do Foreground Service.
     * Mostra o progresso atual de consumo de água e permite
     * abrir o app ao ser tocada.
     *
     * @return Notification configurada para o Foreground Service
     */
    private Notification createOngoingNotification() {
        // Carregar progresso atual do SharedPreferences
        SharedPreferences prefs = getSharedPreferences(
                WaterConstants.PREFS_NAME, MODE_PRIVATE);
        int currentMl = getCurrentMl(prefs);

        // Intent para abrir o app ao tocar na notificação
        Intent openIntent = new Intent(this, MainActivity.class);
        openIntent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent openPendingIntent = PendingIntent.getActivity(
                this, 0, openIntent, PendingIntent.FLAG_IMMUTABLE);

        // Texto do progresso
        String progressText = currentMl >= WaterConstants.getDailyGoal(prefs)
                ? String.format("Meta atingida! %d / %d ml", currentMl, WaterConstants.getDailyGoal(prefs))
                : String.format("%d / %d ml", currentMl, WaterConstants.getDailyGoal(prefs));

        return new NotificationCompat.Builder(this, WaterConstants.CHANNEL_ID_SERVICE)
                .setSmallIcon(R.drawable.ic_water_drop)
                .setContentTitle("Water Shake ativo")
                .setContentText(progressText)
                .setContentIntent(openPendingIntent)
                .setOngoing(true)
                .setSilent(true)
                .build();
    }

    /**
     * Exibe a notificação de shake detectado, perguntando ao usuário
     * se deseja registrar um copo de água (+200ml).
     *
     * Comportamento:
     * - Clicar na notificação → registra a água (via NotificationActionReceiver)
     * - Botão "Sim, registrar!" → mesmo efeito
     * - Limpar/ignorar a notificação → nada é registrado
     * - Auto-dismiss após 30 segundos (para evitar notificações obsoletas)
     */
    /**
     * Exibe a notificação de shake detectado.
     * O texto da notificação adapta-se ao modo selecionado (copo ou garrafa).
     */
    private void showShakeNotification() {
        // PendingIntent que aciona o NotificationActionReceiver
        Intent registerIntent = new Intent(this, NotificationActionReceiver.class);
        registerIntent.setAction(WaterConstants.ACTION_REGISTER_WATER);
        PendingIntent registerPendingIntent = PendingIntent.getBroadcast(
                this, 0, registerIntent,
                PendingIntent.FLAG_IMMUTABLE | PendingIntent.FLAG_UPDATE_CURRENT);

        // Texto dinâmico baseado no modo (copo ou garrafa)
        SharedPreferences prefs = getSharedPreferences(WaterConstants.PREFS_NAME, MODE_PRIVATE);
        int amount = WaterConstants.getRegistrationAmount(prefs);
        boolean isBottleMode = WaterConstants.MODE_BOTTLE.equals(
                prefs.getString(WaterConstants.KEY_MODE, WaterConstants.MODE_CUP));

        String contentText = isBottleMode
                ? String.format("Quer registrar uma garrafa de água? (+%dml)", amount)
                : "Quer registrar um copo de água? (+200ml)";

        String actionText = isBottleMode
                ? String.format("Sim, +%dml!", amount)
                : "Sim, registrar!";

        // Construir a notificação interativa
        Notification notification = new NotificationCompat.Builder(
                this, WaterConstants.CHANNEL_ID_SHAKE)
                .setSmallIcon(R.drawable.ic_water_drop)
                .setContentTitle("Hora de se hidratar!")
                .setContentText(contentText)
                .setContentIntent(registerPendingIntent)
                .addAction(R.drawable.ic_water_drop, actionText, registerPendingIntent)
                .setAutoCancel(true)
                .setTimeoutAfter(30000)
                .setPriority(NotificationCompat.PRIORITY_LOW)
                .setCategory(NotificationCompat.CATEGORY_REMINDER)
                .build();

        try {
            NotificationManagerCompat.from(this).notify(
                    WaterConstants.NOTIFICATION_ID_SHAKE, notification);
        } catch (SecurityException e) {
            // Permissão POST_NOTIFICATIONS não concedida
        }
    }

    // ==================== DETECÇÃO DE SHAKE ====================

    /**
     * Callback do SensorEventListener - processa dados do acelerômetro.
     *
     * Utiliza o mesmo algoritmo da MainActivity:
     * 1. Calcula magnitude: sqrt(x² + y² + z²)
     * 2. Compara com SHAKE_THRESHOLD (12.0 m/s²)
     * 3. Verifica cooldown de 2 segundos
     * 4. Se válido: exibe notificação + vibra
     */
    @Override
    public void onSensorChanged(SensorEvent event) {
        if (event.sensor.getType() != Sensor.TYPE_ACCELEROMETER) return;

        float x = event.values[0];
        float y = event.values[1];
        float z = event.values[2];

        // Calcular magnitude da aceleração (fórmula euclidiana)
        double acceleration = Math.sqrt(x * x + y * y + z * z);
        long now = System.currentTimeMillis();

        // Validar shake: threshold + cooldown
        if (acceleration > WaterConstants.SHAKE_THRESHOLD
                && (now - lastShakeTime) > WaterConstants.SHAKE_COOLDOWN_MS) {
            lastShakeTime = now;
            showShakeNotification();
            vibrateDevice();
        }
    }

    /** Não utilizado, mas obrigatório pela interface SensorEventListener */
    @Override
    public void onAccuracyChanged(Sensor sensor, int accuracy) {}

    // ==================== UTILITÁRIOS ====================

    /**
     * Produz vibração curta (200ms) como feedback tátil ao detectar shake.
     */
    private void vibrateDevice() {
        Vibrator vibrator = (Vibrator) getSystemService(Context.VIBRATOR_SERVICE);
        if (vibrator != null && vibrator.hasVibrator()) {
            vibrator.vibrate(
                    VibrationEffect.createOneShot(200, VibrationEffect.DEFAULT_AMPLITUDE));
        }
    }

    /**
     * Obtém o consumo atual de água, verificando se é o mesmo dia.
     * Se a data mudou, retorna 0 (novo dia = progresso zerado).
     *
     * @param prefs SharedPreferences com os dados salvos
     * @return mililitros consumidos hoje
     */
    private int getCurrentMl(SharedPreferences prefs) {
        SimpleDateFormat dateFmt = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault());
        String today = dateFmt.format(new Date());
        String lastDate = prefs.getString(WaterConstants.KEY_LAST_DATE, "");

        if (!today.equals(lastDate)) {
            return 0; // Novo dia
        }
        return prefs.getInt(WaterConstants.KEY_CURRENT_ML, 0);
    }
}
