package com.example.atvdparcial;

import android.app.Notification;
import android.app.PendingIntent;
import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;
import android.content.SharedPreferences;
import android.os.VibrationEffect;
import android.os.Vibrator;

import androidx.core.app.NotificationCompat;
import androidx.core.app.NotificationManagerCompat;

import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

/**
 * BroadcastReceiver responsável por processar a ação de registrar água
 * quando o usuário clica na notificação de shake detectado.
 *
 * Fluxo:
 * 1. Usuário clica na notificação ou no botão "Sim, registrar!"
 * 2. Este receiver é acionado com a action ACTION_REGISTER_WATER
 * 3. Atualiza o SharedPreferences (o que dispara o prefsListener na MainActivity)
 * 4. Vibra o dispositivo como confirmação tátil
 * 5. Cancela a notificação de shake
 * 6. Atualiza a notificação persistente do serviço com o novo progresso
 */
public class NotificationActionReceiver extends BroadcastReceiver {

    @Override
    public void onReceive(Context context, Intent intent) {
        if (!WaterConstants.ACTION_REGISTER_WATER.equals(intent.getAction())) {
            return;
        }

        SharedPreferences prefs = context.getSharedPreferences(
                WaterConstants.PREFS_NAME, Context.MODE_PRIVATE);

        SimpleDateFormat dateFmt = new SimpleDateFormat("yyyy-MM-dd", Locale.getDefault());
        SimpleDateFormat timeFmt = new SimpleDateFormat("HH:mm", Locale.getDefault());
        Date now = new Date();
        String today = dateFmt.format(now);

        String lastDate = prefs.getString(WaterConstants.KEY_LAST_DATE, "");
        int currentMl = today.equals(lastDate)
                ? prefs.getInt(WaterConstants.KEY_CURRENT_ML, 0)
                : 0;

        // Adicionar ml (200ml no modo copo, ou tamanho da garrafa)
        int amount = WaterConstants.getRegistrationAmount(prefs);
        currentMl += amount;

        // Salvar progresso (dispara o OnSharedPreferenceChangeListener na MainActivity)
        prefs.edit()
                .putInt(WaterConstants.KEY_CURRENT_ML, currentMl)
                .putString(WaterConstants.KEY_LAST_DATE, today)
                .putString(WaterConstants.KEY_LAST_TIME, timeFmt.format(now))
                .apply();

        // Vibração como confirmação tátil do registro
        vibrateDevice(context);

        NotificationManagerCompat notificationManager = NotificationManagerCompat.from(context);

        // Cancelar a notificação de shake
        notificationManager.cancel(WaterConstants.NOTIFICATION_ID_SHAKE);

        // Atualizar notificação persistente do serviço
        updateServiceNotification(context, notificationManager, currentMl);
    }

    /**
     * Vibração curta (300ms) como confirmação de registro via notificação.
     */
    private void vibrateDevice(Context context) {
        Vibrator vibrator = (Vibrator) context.getSystemService(Context.VIBRATOR_SERVICE);
        if (vibrator != null && vibrator.hasVibrator()) {
            vibrator.vibrate(
                    VibrationEffect.createOneShot(300, VibrationEffect.DEFAULT_AMPLITUDE));
        }
    }

    private void updateServiceNotification(Context context,
                                           NotificationManagerCompat notificationManager,
                                           int currentMl) {
        SharedPreferences prefs = context.getSharedPreferences(
                WaterConstants.PREFS_NAME, Context.MODE_PRIVATE);
        int dailyGoal = WaterConstants.getDailyGoal(prefs);

        Intent openIntent = new Intent(context, MainActivity.class);
        openIntent.setFlags(Intent.FLAG_ACTIVITY_SINGLE_TOP);
        PendingIntent openPendingIntent = PendingIntent.getActivity(
                context, 0, openIntent, PendingIntent.FLAG_IMMUTABLE);

        String progressText = currentMl >= dailyGoal
                ? String.format("Meta atingida! %d / %d ml", currentMl, dailyGoal)
                : String.format("%d / %d ml", currentMl, dailyGoal);

        Notification notification = new NotificationCompat.Builder(
                context, WaterConstants.CHANNEL_ID_SERVICE)
                .setSmallIcon(R.drawable.ic_water_drop)
                .setContentTitle("Water Shake ativo")
                .setContentText(progressText)
                .setContentIntent(openPendingIntent)
                .setOngoing(true)
                .setSilent(true)
                .build();

        try {
            notificationManager.notify(WaterConstants.NOTIFICATION_ID_SERVICE, notification);
        } catch (SecurityException e) {
            // Permissão não concedida
        }
    }
}
