package com.example.atvdparcial;

/**
 * Classe de constantes compartilhadas entre os componentes do Water Shake.
 *
 * Centraliza os valores usados pela MainActivity, WaterShakeService
 * e NotificationActionReceiver, evitando duplicação e garantindo consistência.
 *
 * Esta classe não pode ser instanciada (construtor privado).
 */
public final class WaterConstants {

    /** Construtor privado para impedir instanciação */
    private WaterConstants() {}

    // ==================== SHARED PREFERENCES ====================

    /** Nome do arquivo SharedPreferences */
    public static final String PREFS_NAME = "water_shake_prefs";

    /** Chave: mililitros consumidos no dia */
    public static final String KEY_CURRENT_ML = "current_ml";

    /** Chave: data do último registro (formato yyyy-MM-dd) */
    public static final String KEY_LAST_DATE = "last_date";

    /** Chave: horário do último registro (formato HH:mm) */
    public static final String KEY_LAST_TIME = "last_time";

    /** Chave: estado do switch de detecção em segundo plano */
    public static final String KEY_SERVICE_ENABLED = "service_enabled";

    /** Chave: modo de registro (copo ou garrafa) */
    public static final String KEY_MODE = "registration_mode";

    /** Chave: tamanho da garrafa em ml (modo garrafa) */
    public static final String KEY_BOTTLE_SIZE = "bottle_size";

    // ==================== MODOS DE REGISTRO ====================

    /** Modo copo: cada shake = 200ml fixo */
    public static final String MODE_CUP = "cup";

    /** Modo garrafa: cada shake = tamanho da garrafa definido pelo usuário */
    public static final String MODE_BOTTLE = "bottle";

    // ==================== METAS E VALORES ====================

    /** Chave: meta diária personalizada pelo usuário (em ml) */
    public static final String KEY_DAILY_GOAL = "daily_goal";

    /** Meta diária padrão de consumo de água em mililitros */
    public static final int DEFAULT_DAILY_GOAL = 2000;

    /** Quantidade de água registrada por shake no modo copo (em ml) */
    public static final int ML_PER_SHAKE = 200;

    /** Tamanho padrão da garrafa em ml */
    public static final int DEFAULT_BOTTLE_SIZE = 500;

    // ==================== UTILITÁRIOS ====================

    /**
     * Retorna a meta diária de consumo configurada pelo usuário.
     *
     * @param prefs SharedPreferences com a meta salva
     * @return meta diária em mililitros
     */
    public static int getDailyGoal(android.content.SharedPreferences prefs) {
        return prefs.getInt(KEY_DAILY_GOAL, DEFAULT_DAILY_GOAL);
    }

    /**
     * Retorna a quantidade de ml a registrar por shake,
     * de acordo com o modo selecionado (copo ou garrafa).
     *
     * @param prefs SharedPreferences com o modo e tamanho da garrafa salvos
     * @return mililitros a registrar por shake
     */
    public static int getRegistrationAmount(android.content.SharedPreferences prefs) {
        String mode = prefs.getString(KEY_MODE, MODE_CUP);
        if (MODE_BOTTLE.equals(mode)) {
            return prefs.getInt(KEY_BOTTLE_SIZE, DEFAULT_BOTTLE_SIZE);
        }
        return ML_PER_SHAKE;
    }

    // ==================== DETECÇÃO DE SHAKE ====================

    /**
     * Limiar de aceleração para considerar um shake válido (m/s²).
     * A gravidade (~9.8) fica abaixo deste valor, evitando falsos positivos.
     */
    public static final float SHAKE_THRESHOLD = 12.0f;

    /**
     * Tempo mínimo entre duas detecções de shake (em milissegundos).
     * Evita registros duplicados por um único movimento.
     */
    public static final long SHAKE_COOLDOWN_MS = 2000;

    // ==================== CANAIS DE NOTIFICAÇÃO ====================

    /** ID do canal para a notificação persistente do serviço (baixa prioridade) */
    public static final String CHANNEL_ID_SERVICE = "water_shake_service";

    /** ID do canal para notificações de shake detectado (alta prioridade) */
    public static final String CHANNEL_ID_SHAKE = "water_shake_detection";

    // ==================== IDs DE NOTIFICAÇÃO ====================

    /** ID da notificação persistente do Foreground Service */
    public static final int NOTIFICATION_ID_SERVICE = 1;

    /** ID da notificação de shake detectado (pergunta ao usuário) */
    public static final int NOTIFICATION_ID_SHAKE = 2;

    // ==================== ACTIONS DE INTENT ====================

    /** Action: registrar consumo de água (usado pelo BroadcastReceiver) */
    public static final String ACTION_REGISTER_WATER = "com.example.atvdparcial.REGISTER_WATER";

    /** Action: notificar que o consumo foi atualizado (para atualizar a UI) */
    public static final String ACTION_WATER_UPDATED = "com.example.atvdparcial.WATER_UPDATED";
}
