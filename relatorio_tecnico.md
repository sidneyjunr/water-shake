# RELATÓRIO TÉCNICO — WATER SHAKE

**Disciplina:** Desenvolvimento para Plataformas Móveis (N700)

**Data de entrega:** 30/03/2026

---

## Capa

**Aplicativo:** Water Shake — Hidratação Inteligente

**Integrantes:**

| # | Nome Completo | Matrícula |
|---|---------------|-----------|
| 1 | Sidney Ferreira | ___________ |
| 2 | Mario Fernandes | ___________ |
| 3 | Paulo Vasconcelos | ___________ |

---

## 1. Identificação e Análise do Problema

### 1.1 Contexto

A desidratação é um problema de saúde pública subestimado. Segundo a Sociedade Brasileira de Alimentação e Nutrição (SBAN), a recomendação diária de ingestão de água para adultos varia entre 2.000 ml e 3.000 ml, dependendo do peso, clima e nível de atividade física. Apesar disso, pesquisas indicam que grande parte da população brasileira não atinge essa meta diária, seja por esquecimento, rotina agitada ou simplesmente falta de acompanhamento.

### 1.2 Problema Identificado

**A dificuldade de monitorar e manter o hábito de consumo adequado de água ao longo do dia.**

Os aplicativos de hidratação existentes no mercado dependem, em sua maioria, de registro manual: o usuário precisa abrir o app, localizar o botão de registro e informar a quantidade. Esse processo, por mais simples que pareça, gera atrito e abandono. Com o tempo, o usuário deixa de registrar e perde a noção do quanto bebeu.

### 1.3 Público-alvo

- Estudantes universitários e profissionais com rotinas intensas.
- Pessoas que desejam melhorar hábitos de saúde de forma prática.
- Usuários de smartphones Android que buscam soluções simples e rápidas.

### 1.4 Pesquisa de Soluções Existentes

| Aplicativo | Registro | Sensor | Limitação |
|------------|----------|--------|-----------|
| WaterMinder | Manual (botão) | Nenhum | Exige interação ativa com a interface |
| Hydro Coach | Manual (botão) | Nenhum | Depende de lembretes passivos |
| Plant Nanny | Manual (gamificado) | Nenhum | Foco em gamificação, não em praticidade |

Nenhuma das soluções analisadas utiliza sensores nativos do dispositivo para simplificar o registro. Essa lacuna representa a oportunidade explorada pelo Water Shake.

---

## 2. Definição da Solução

### 2.1 Visão Geral

O **Water Shake** é um aplicativo Android de saúde que substitui o registro manual de consumo de água por um gesto físico natural. O usuário agita (shake) o celular — simulando o ato de beber água ou balançar uma garrafa — e o acelerômetro do dispositivo detecta o movimento, registrando automaticamente o consumo.

### 2.2 Escopo do MVP

- Detecção de shake via acelerômetro com threshold e cooldown para evitar falsos positivos.
- Interface moderna seguindo Material Design 3.
- Dois modos de registro: **copo** (200 ml fixo) e **garrafa** (tamanho personalizado).
- Meta diária personalizável pelo usuário.
- Progresso visual circular com porcentagem.
- Persistência local via SharedPreferences com reset automático diário.
- Modo contínuo (Foreground Service) para detecção em segundo plano com notificação interativa.
- Feedback tátil (vibração) ao registrar.

### 2.3 Funcionalidades Principais

| Funcionalidade | Descrição |
|----------------|-----------|
| Detecção de shake | Sensor acelerômetro detecta agitação e registra consumo |
| Modo copo/garrafa | Permite escolher entre 200 ml fixos ou tamanho de garrafa personalizado |
| Meta personalizável | O usuário define sua meta diária (ex: 2000 ml, 3000 ml) |
| Progresso circular | Indicador visual com ml consumidos, meta e porcentagem |
| Modo contínuo | Foreground Service que detecta shakes mesmo com o app fechado |
| Notificação interativa | Ao detectar shake em segundo plano, pergunta se deseja registrar |
| Reset diário | Botão FAB para zerar progresso + reset automático ao mudar de dia |
| Feedback tátil | Vibração ao registrar consumo (modo direto e via notificação) |

### 2.4 Requisitos Funcionais

| ID | Requisito | Prioridade |
|----|-----------|------------|
| RF01 | O app deve detectar o gesto de shake via acelerômetro | Alta |
| RF02 | Cada shake no modo copo deve registrar +200 ml | Alta |
| RF03 | Cada shake no modo garrafa deve registrar +N ml (definido pelo usuário) | Alta |
| RF04 | O progresso deve ser exibido em um indicador circular | Alta |
| RF05 | O progresso deve ser persistido localmente (SharedPreferences) | Alta |
| RF06 | O progresso deve ser resetado automaticamente ao iniciar um novo dia | Alta |
| RF07 | O usuário deve poder resetar o progresso manualmente | Média |
| RF08 | O app deve funcionar em segundo plano (Foreground Service) | Alta |
| RF09 | Ao detectar shake em segundo plano, exibir notificação interativa | Alta |
| RF10 | O usuário deve poder personalizar a meta diária de consumo | Média |
| RF11 | O app deve fornecer feedback tátil (vibração) ao registrar | Média |
| RF12 | O app deve exibir o horário do último registro | Baixa |
| RF13 | O app deve contar o número de copos/garrafas consumidos | Baixa |

### 2.5 Requisitos Não Funcionais

| ID | Requisito | Categoria |
|----|-----------|-----------|
| RNF01 | A interface deve seguir as diretrizes do Material Design 3 | Usabilidade |
| RNF02 | O app deve funcionar em dispositivos com Android 8.0+ (API 26) | Compatibilidade |
| RNF03 | O cooldown entre shakes deve ser de no mínimo 2 segundos | Desempenho |
| RNF04 | O sensor deve ser desregistrado em onPause() para economia de bateria | Desempenho |
| RNF05 | Notificações do modo contínuo devem ser silenciosas (sem som) | Usabilidade |
| RNF06 | O app deve funcionar apenas em orientação retrato | Usabilidade |
| RNF07 | O app deve solicitar apenas permissões estritamente necessárias | Segurança |
| RNF08 | O código deve ser organizado e comentado em português | Manutenibilidade |

---

## 3. Prototipação

### 3.1 Wireframes

Os wireframes foram criados seguindo os princípios do Material Design 3, com paleta de cores em tons de azul (#2196F3) e fundo claro (#F5FAFF).

**Tela principal — Estrutura de blocos:**

```
┌──────────────────────────────┐
│      💧 Water Shake          │  ← Título + ícone
│     Hidratação inteligente   │  ← Subtítulo
├──────────────────────────────┤
│                              │
│     ┌──────────────────┐     │
│     │   ╭──────────╮   │     │
│     │   │  💧       │   │     │  ← Progresso circular
│     │   │   800     │   │     │     com ml, meta e %
│     │   │ / 2000 ml │   │     │
│     │   │   40%     │   │     │
│     │   ╰──────────╯   │     │
│     └──────────────────┘     │
│                              │
│  ┌────────────────────────┐  │
│  │ 📱 Modo de registro    │  │
│  │ [ Copo ] [ Garrafa ]   │  │  ← Toggle copo/garrafa
│  │ Agite para registrar   │  │
│  └────────────────────────┘  │
│                              │
│  ┌───────────┐┌───────────┐  │
│  │  Consumo  ││  Último   │  │  ← Cards de estatísticas
│  │  4 copos  ││  14:30    │  │
│  └───────────┘└───────────┘  │
│                              │
│  ┌────────────────────────┐  │
│  │ Modo contínuo    [🔘]  │  │  ← Switch serviço
│  │ Detecta em 2º plano   │  │
│  └────────────────────────┘  │
│                         🔄  │  ← FAB reset
└──────────────────────────────┘
```

> **Nota:** Os wireframes finais em alta fidelidade devem ser elaborados no Figma ou Canva e incluídos como imagens neste relatório. O diagrama acima representa a estrutura lógica dos componentes.

*(Inserir aqui as capturas de tela dos wireframes criados no Figma/Canva)*

### 3.2 Paleta de Cores

| Elemento | Cor | Hex |
|----------|-----|-----|
| Primária | Azul | #2196F3 |
| Primária escura | Azul escuro | #1976D2 |
| Primária clara | Azul claro | #64B5F6 |
| Acento | Azul acento | #03A9F4 |
| Fundo | Azul muito claro | #F5FAFF |
| Cards | Azul suave | #E3F2FD |
| Trilha do progresso | Azul pastel | #BBDEFB |
| Texto secundário | Cinza azulado | #78909C |

### 3.3 Componentes Material Design 3 Utilizados

- `CircularProgressIndicator` — progresso de consumo
- `MaterialCardView` — cards de modo, estatísticas e modo contínuo
- `MaterialButtonToggleGroup` — alternância copo/garrafa
- `MaterialSwitch` — ativar/desativar modo contínuo
- `FloatingActionButton` — reset do progresso
- `MaterialAlertDialogBuilder` — diálogos de confirmação (reset, meta)
- `Snackbar` — feedback de ações
- `TextInputLayout` com `TextInputEditText` — input do tamanho da garrafa

---

## 4. Desenvolvimento

### 4.1 Stack Tecnológica

| Item | Tecnologia |
|------|------------|
| Linguagem | Java |
| IDE | Android Studio |
| Min SDK | 26 (Android 8.0) |
| Target SDK | 36 |
| UI | XML + Material Design 3 |
| Componentes MD3 | material:1.13.0 |
| Persistência | SharedPreferences |
| Sensor | TYPE_ACCELEROMETER via SensorManager |
| Serviço | Foreground Service (tipo health) |
| Versionamento | Git / GitHub |

### 4.2 Arquitetura do Aplicativo

O aplicativo segue uma arquitetura baseada em componentes Android nativos:

```
┌─────────────────────────────────────────────────────┐
│                    MainActivity                      │
│              (SensorEventListener)                   │
│                                                     │
│  • UI (Material Design 3)                           │
│  • Detecção de shake (modo direto)                  │
│  • Diálogos (reset, meta diária)                    │
│  • OnSharedPreferenceChangeListener                 │
└──────────────┬──────────────────────┬───────────────┘
               │                      │
               │  SharedPreferences   │
               │   (fonte de verdade) │
               │                      │
┌──────────────▼──────────┐ ┌────────▼────────────────┐
│   WaterShakeService     │ │ NotificationAction-      │
│   (Foreground Service)  │ │ Receiver                 │
│                         │ │ (BroadcastReceiver)      │
│ • Sensor em 2º plano   │ │                          │
│ • Notificação shake     │ │ • Registra água          │
│ • Notificação ongoing   │ │ • Vibra confirmação      │
│ • Vibração              │ │ • Atualiza notificação   │
└─────────────────────────┘ └──────────────────────────┘
               │                      │
               └──────────┬───────────┘
                          │
              ┌───────────▼───────────┐
              │   WaterConstants      │
              │   (Constantes)        │
              │                       │
              │ • Chaves de prefs     │
              │ • IDs de notificação  │
              │ • Threshold / cooldown│
              │ • Métodos utilitários │
              └───────────────────────┘
```

### 4.3 Estrutura de Arquivos

```
app/src/main/
├── java/com/example/atvdparcial/
│   ├── MainActivity.java              # Activity principal com UI e sensor
│   ├── WaterShakeService.java         # Foreground Service para 2º plano
│   ├── NotificationActionReceiver.java # Receiver das ações de notificação
│   └── WaterConstants.java            # Constantes compartilhadas
│
├── res/
│   ├── layout/
│   │   └── activity_main.xml          # Layout com ConstraintLayout + MD3
│   ├── drawable/
│   │   ├── ic_water_drop.xml          # Ícone de gota d'água
│   │   ├── ic_phone_shake.xml         # Ícone de celular balançando
│   │   ├── ic_refresh.xml             # Ícone de reset
│   │   ├── ic_edit.xml                # Ícone de editar (meta)
│   │   ├── ic_launcher_foreground.xml # Ícone do app (foreground)
│   │   └── ic_launcher_background.xml # Ícone do app (background)
│   ├── values/
│   │   ├── colors.xml                 # Paleta de cores azul
│   │   ├── strings.xml                # Strings em português
│   │   └── themes.xml                 # Tema Material3 customizado
│   └── values-night/
│       └── themes.xml                 # Tema noturno
│
└── AndroidManifest.xml                # Permissões, serviço e receiver
```

### 4.4 Algoritmo de Detecção de Shake

```
Entrada: valores do acelerômetro (x, y, z)

1. Calcular magnitude: aceleração = √(x² + y² + z²)
2. SE aceleração > THRESHOLD (12.0 m/s²)
   E tempo_atual - último_shake > COOLDOWN (2000 ms):

   ENTÃO:
     a. Registrar último_shake = tempo_atual
     b. SE modo direto (app aberto, serviço OFF):
        → Registrar consumo imediatamente
        → Vibrar celular
        → Mostrar Snackbar de confirmação
     c. SE modo contínuo (serviço ON):
        → Vibrar celular
        → Exibir notificação: "Quer registrar?"
        → SE usuário clica → NotificationActionReceiver registra
        → SE usuário ignora → nada acontece
```

### 4.5 Fluxo de Comunicação entre Componentes

O padrão de comunicação entre componentes usa SharedPreferences como fonte central de verdade:

1. **Registro via shake direto (app aberto, serviço OFF):**
   - `MainActivity.onShakeDetected()` → grava em SharedPreferences → `updateUI()`

2. **Registro via notificação (serviço ON):**
   - `WaterShakeService` detecta shake → exibe notificação
   - Usuário clica → `NotificationActionReceiver.onReceive()` → grava em SharedPreferences
   - `MainActivity.OnSharedPreferenceChangeListener` detecta mudança → `updateUI()`

Esse padrão garante que a UI sempre reflita o estado mais recente, mesmo quando o registro acontece fora da Activity.

### 4.6 Permissões Utilizadas

| Permissão | Tipo | Finalidade |
|-----------|------|------------|
| `VIBRATE` | Normal (automática) | Feedback tátil ao registrar consumo |
| `FOREGROUND_SERVICE` | Normal (automática) | Executar serviço em primeiro plano |
| `FOREGROUND_SERVICE_HEALTH` | Normal (automática) | Tipo do serviço (saúde/sensor) |
| `HIGH_SAMPLING_RATE_SENSORS` | Normal (automática) | Acesso ao acelerômetro no serviço |
| `POST_NOTIFICATIONS` | Runtime (API 33+) | Exibir notificações ao usuário |

### 4.7 Prints da Aplicação

*(Inserir aqui capturas de tela do aplicativo em funcionamento:)*

1. Tela principal com progresso zerado
2. Tela após alguns registros (progresso parcial)
3. Tela com meta atingida (100%)
4. Modo garrafa selecionado com campo de tamanho
5. Diálogo de meta diária personalizada
6. Diálogo de confirmação de reset
7. Notificação do modo contínuo (ongoing)
8. Notificação de shake detectado ("Quer registrar?")

---

## 5. Código-Fonte Comentado

O código-fonte completo está disponível no repositório GitHub e no arquivo ZIP anexo. Todos os arquivos Java possuem comentários explicativos em português, documentando:

- Propósito de cada classe e método (Javadoc).
- Lógica de negócio (detecção de shake, cooldown, registro).
- Decisões de design (SharedPreferences listener vs. BroadcastReceiver).
- Constantes com descrição de uso.

**Repositório GitHub:** *(inserir link do repositório)*

---

## 6. Considerações Finais

### 6.1 Diferenciais do Water Shake

- **Uso de sensor nativo:** O acelerômetro transforma o registro de água em um gesto natural, eliminando a fricção de apps manuais.
- **Modo contínuo:** O Foreground Service permite monitorar o consumo mesmo com o app fechado, perguntando via notificação para evitar registros acidentais.
- **Dois modos de registro:** Atende tanto quem bebe em copos (200 ml) quanto quem usa garrafas de tamanhos variados.
- **Meta personalizável:** Cada usuário pode definir sua meta de acordo com seu peso, atividade e clima.
- **Interface Material Design 3:** Componentes modernos garantem boa usabilidade e acessibilidade.

### 6.2 Dificuldades Encontradas

- **Permissão FOREGROUND_SERVICE_HEALTH:** A partir do Android 14, serviços do tipo `health` exigem permissões adicionais de sensor (`HIGH_SAMPLING_RATE_SENSORS`).
- **Canais de notificação:** O Android cacheia as configurações do canal após a criação; mudanças (como remover som) exigem reinstalação do app.
- **Comunicação Service ↔ Activity:** O padrão de BroadcastReceiver com `RECEIVER_NOT_EXPORTED` não funcionou de forma confiável. A solução adotada foi usar `OnSharedPreferenceChangeListener`, mais direto e eficiente para comunicação no mesmo processo.

### 6.3 Possíveis Melhorias Futuras

- Histórico semanal/mensal com gráficos de consumo.
- Lembretes periódicos para beber água.
- Integração com Google Fit / Health Connect.
- Widget na tela inicial para visualização rápida.
- Temas claro/escuro com cores personalizáveis.

---

*Relatório elaborado para a disciplina de Desenvolvimento para Plataformas Móveis — 2026.*
