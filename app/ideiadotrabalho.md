# Contexto do Projeto: Water Shake (Android Nativo)

## 🎯 Objetivo do Agente (Claude Code)
Você deve atuar como um Desenvolvedor Android Sênior para criar um MVP (Produto Mínimo Viável) de um aplicativo de hidratação interativo. O foco é a implementação técnica do sensor de movimento e uma interface moderna com Material Design 3.

---

## 📝 Descrição do Produto
O **Water Shake** é um app de saúde que substitui o registro manual de consumo de água por um gesto físico.
- **Gesto:** O usuário simula o ato de beber ou balançar uma garrafa.
- **Detecção:** Uso do Acelerômetro para identificar o padrão de movimento ("Shake").
- **Meta:** Adicionar 200ml de água a cada detecção validada.

---

## 🛠️ Stack Tecnológica e Restrições
- **Linguagem:** Kotlin (preferencial) ou Java.
- **Plataforma:** Android Nativo (Min SDK 24, Target SDK 34/35).
- **UI:** XML com Material Design 3 ou Jetpack Compose.
- **Sensores:** `SensorManager` (TYPE_ACCELEROMETER).
- **Persistência:** `SharedPreferences` ou `DataStore` para salvar o progresso diário.

---

## 📋 Requisitos de Implementação (Backlog)

### 1. Detecção de Movimento (Core)
- Implementar `SensorEventListener`.
- Calcular a força da aceleração: $sqrt(x^2 + y^2 + z^2)$.
- Definir um **Threshold** (ex: 12.0f) para evitar falsos positivos.
- Implementar um **Cooldown** de 2 segundos entre registros.

### 2. Interface (UX/UI)
- **Tela Única:** Exibir um progresso circular ou uma "onda" de água que sobe conforme o consumo.
- **Contador:** Texto centralizado: "X / 2000 ml".
- **Botão de Reset:** FAB (Floating Action Button) ou botão de texto para zerar o dia.
- **Cores:** Palette baseada em tons de azul (#2196F3) e branco.

### 3. Ciclo de Vida (Activity Lifecycle)
- Registrar o sensor no `onResume()`.
- Desregistrar o sensor no `onPause()` para economizar bateria.

---

## 📊 Estrutura de Dados Sugerida
```kotlin
data class WaterProgress(
    val currentML: Int,
    val dailyGoal: Int = 2000,
    val lastUpdate: Long
)

1º Sidney Ferreira
2º Mario Fernandes
3º Paulo Vasconcelos

O levantamento do problema real precisa ser feito também. Eu te trouxe a ideia porém precisa passar pro papel. Falta a definição da solução, a prototipação, o desenvolvimento já fizemos(que seria o aplicativo, creio eu) e Falta a elaboração do relatório técnico