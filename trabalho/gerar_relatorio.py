# -*- coding: utf-8 -*-
"""
Script para gerar o Relatório Técnico do Water Shake em PDF.
Usa fpdf2 com fontes TrueType do Windows para suporte a acentuação.
"""

from fpdf import FPDF
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)

# ============================================================
# Classe do PDF personalizada
# ============================================================

class RelatorioPDF(FPDF):
    def __init__(self):
        super().__init__()
        self.set_auto_page_break(auto=True, margin=25)

        # Registrar fontes TrueType do Windows para suporte UTF-8
        font_dir = "C:/Windows/Fonts"
        self.add_font("Segoe", "", os.path.join(font_dir, "segoeui.ttf"))
        self.add_font("Segoe", "B", os.path.join(font_dir, "segoeuib.ttf"))
        self.add_font("Segoe", "I", os.path.join(font_dir, "segoeuii.ttf"))
        self.add_font("Consolas", "", os.path.join(font_dir, "consola.ttf"))
        self.add_font("Consolas", "B", os.path.join(font_dir, "consolab.ttf"))

    def header(self):
        if self.page_no() > 1:
            self.set_font("Segoe", "I", 8)
            self.set_text_color(120, 120, 120)
            self.cell(0, 8, "Water Shake - Relatório Técnico | N700 - Desenvolvimento para Plataformas Móveis", align="C")
            self.ln(4)
            self.set_draw_color(33, 150, 243)
            self.set_line_width(0.5)
            self.line(10, self.get_y(), 200, self.get_y())
            self.ln(6)

    def footer(self):
        if self.page_no() > 1:
            self.set_y(-15)
            self.set_font("Segoe", "I", 8)
            self.set_text_color(150, 150, 150)
            self.cell(0, 10, f"Página {self.page_no() - 1}", align="C")

    def titulo_secao(self, numero, titulo):
        self.set_font("Segoe", "B", 16)
        self.set_text_color(33, 150, 243)
        self.cell(0, 12, f"{numero}. {titulo}", new_x="LMARGIN", new_y="NEXT")
        self.set_draw_color(33, 150, 243)
        self.set_line_width(0.8)
        self.line(10, self.get_y(), 200, self.get_y())
        self.ln(6)

    def subtitulo(self, texto):
        self.set_font("Segoe", "B", 12)
        self.set_text_color(25, 118, 210)
        self.cell(0, 8, texto, new_x="LMARGIN", new_y="NEXT")
        self.ln(2)

    def texto(self, texto):
        self.set_font("Segoe", "", 11)
        self.set_text_color(40, 40, 40)
        self.multi_cell(0, 6, texto)
        self.ln(3)

    def bullet(self, texto):
        self.set_font("Segoe", "", 11)
        self.set_text_color(40, 40, 40)
        x = self.get_x()
        self.cell(8, 6, "•")
        self.multi_cell(0, 6, texto)
        self.ln(1)

    def bullet_bold(self, titulo, descricao):
        self.set_font("Segoe", "B", 11)
        self.set_text_color(40, 40, 40)
        self.cell(8, 6, "•")
        w_titulo = self.get_string_width(titulo + ": ")
        self.cell(w_titulo, 6, titulo + ": ")
        self.set_font("Segoe", "", 11)
        self.multi_cell(0, 6, descricao)
        self.ln(1)

    def codigo(self, titulo_arquivo, conteudo, max_lines=None):
        """Insere bloco de código com fundo cinza."""
        self.set_font("Segoe", "B", 10)
        self.set_text_color(33, 150, 243)
        self.cell(0, 7, titulo_arquivo, new_x="LMARGIN", new_y="NEXT")
        self.ln(1)

        self.set_font("Consolas", "", 6.5)
        self.set_text_color(30, 30, 30)

        lines = conteudo.split("\n")
        if max_lines and len(lines) > max_lines:
            lines = lines[:max_lines]
            lines.append(f"    // ... ({len(conteudo.split(chr(10))) - max_lines} linhas restantes)")

        for line in lines:
            # Verificar se precisa nova página
            if self.get_y() > 270:
                self.add_page()

            # Fundo cinza claro
            self.set_fill_color(245, 245, 245)
            # Limitar texto para não ultrapassar a margem
            safe_line = line.replace("\t", "    ")
            if len(safe_line) > 120:
                safe_line = safe_line[:117] + "..."
            self.cell(190, 4, safe_line, fill=True, new_x="LMARGIN", new_y="NEXT")

        self.ln(4)

    def tabela_simples(self, headers, rows):
        """Tabela simples com cabeçalho azul."""
        col_w = 190 / len(headers)

        # Cabeçalho
        self.set_font("Segoe", "B", 10)
        self.set_fill_color(33, 150, 243)
        self.set_text_color(255, 255, 255)
        for h in headers:
            self.cell(col_w, 8, h, border=1, fill=True, align="C")
        self.ln()

        # Linhas
        self.set_font("Segoe", "", 10)
        self.set_text_color(40, 40, 40)
        fill = False
        for row in rows:
            if self.get_y() > 270:
                self.add_page()
            self.set_fill_color(240, 248, 255) if fill else self.set_fill_color(255, 255, 255)
            for cell_text in row:
                self.cell(col_w, 7, cell_text, border=1, fill=True, align="C")
            self.ln()
            fill = not fill
        self.ln(4)

    def tabela_2col(self, headers, rows, col1_w=70, col2_w=120):
        """Tabela de 2 colunas com larguras customizadas."""
        # Cabeçalho
        self.set_font("Segoe", "B", 10)
        self.set_fill_color(33, 150, 243)
        self.set_text_color(255, 255, 255)
        self.cell(col1_w, 8, headers[0], border=1, fill=True, align="C")
        self.cell(col2_w, 8, headers[1], border=1, fill=True, align="C")
        self.ln()

        # Linhas
        self.set_font("Segoe", "", 10)
        self.set_text_color(40, 40, 40)
        fill = False
        for row in rows:
            if self.get_y() > 270:
                self.add_page()
            if fill:
                self.set_fill_color(240, 248, 255)
            else:
                self.set_fill_color(255, 255, 255)
            self.cell(col1_w, 7, row[0], border=1, fill=True)
            self.cell(col2_w, 7, row[1], border=1, fill=True)
            self.ln()
            fill = not fill
        self.ln(4)


# ============================================================
# Leitura dos arquivos-fonte
# ============================================================

def ler_arquivo(caminho_relativo):
    caminho = os.path.join(PROJECT_DIR, caminho_relativo)
    with open(caminho, "r", encoding="utf-8") as f:
        return f.read()

# ============================================================
# Geração do relatório
# ============================================================

def gerar_relatorio():
    pdf = RelatorioPDF()

    # ========== CAPA ==========
    pdf.add_page()
    pdf.ln(20)

    # Logo / título da universidade
    pdf.set_font("Segoe", "B", 14)
    pdf.set_text_color(33, 150, 243)
    pdf.cell(0, 10, "UNIVERSIDADE DE FORTALEZA - UNIFOR", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Segoe", "", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.cell(0, 8, "Centro de Ciências Tecnológicas", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 8, "N700 - Desenvolvimento para Plataformas Móveis", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(25)

    # Título do trabalho
    pdf.set_font("Segoe", "B", 28)
    pdf.set_text_color(33, 150, 243)
    pdf.cell(0, 15, "Water Shake", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.set_font("Segoe", "I", 14)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 10, "Hidratação Inteligente via Sensor de Movimento", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(5)

    # Linha decorativa
    pdf.set_draw_color(33, 150, 243)
    pdf.set_line_width(1.5)
    pdf.line(60, pdf.get_y(), 150, pdf.get_y())

    pdf.ln(10)

    pdf.set_font("Segoe", "", 12)
    pdf.set_text_color(60, 60, 60)
    pdf.cell(0, 8, "Relatório Técnico - Atividade Parcial (Prática)", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(25)

    # Integrantes
    pdf.set_font("Segoe", "B", 12)
    pdf.set_text_color(33, 150, 243)
    pdf.cell(0, 8, "Equipe:", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    integrantes = [
        ("Sidney Ferreira Baptista Junior", "2425146"),
        ("Mario Genivan Aguiar Soares", "2425092"),
        ("Pedro Lucas Caetano Vasconcelos", "2425069"),
        ("Siuvley Teles de Oliveira Queirós", "2425057"),
    ]

    for nome, matricula in integrantes:
        pdf.set_font("Segoe", "", 11)
        pdf.set_text_color(50, 50, 50)
        pdf.cell(0, 7, f"{nome} — Matrícula: {matricula}", align="C", new_x="LMARGIN", new_y="NEXT")

    pdf.ln(25)

    pdf.set_font("Segoe", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 7, "Fortaleza - CE", align="C", new_x="LMARGIN", new_y="NEXT")
    pdf.cell(0, 7, "Março de 2026", align="C", new_x="LMARGIN", new_y="NEXT")

    # ========== SUMÁRIO ==========
    pdf.add_page()
    pdf.set_font("Segoe", "B", 18)
    pdf.set_text_color(33, 150, 243)
    pdf.cell(0, 12, "Sumário", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(5)

    sumario = [
        "1. Identificação e Análise do Problema",
        "2. Solução Proposta",
        "3. Requisitos",
        "4. Prototipação",
        "5. Arquitetura do Aplicativo",
        "6. Uso de Sensores e Recursos Nativos",
        "7. Material Design e Interface",
        "8. Código-Fonte Comentado",
        "9. Testes e Validação",
        "10. Conclusão",
        "Anexos",
    ]
    for item in sumario:
        pdf.set_font("Segoe", "", 12)
        pdf.set_text_color(50, 50, 50)
        pdf.cell(0, 8, item, new_x="LMARGIN", new_y="NEXT")

    # ========== 1. PROBLEMA ==========
    pdf.add_page()
    pdf.titulo_secao("1", "Identificação e Análise do Problema")

    pdf.subtitulo("1.1 Contexto")
    pdf.texto(
        "A desidratação é um problema de saúde pública frequentemente subestimado. "
        "Segundo a Organização Mundial da Saúde (OMS), a ingestão adequada de água é essencial "
        "para o funcionamento do organismo, auxiliando na regulação da temperatura corporal, "
        "transporte de nutrientes e eliminação de toxinas. No entanto, grande parte da população "
        "não consome a quantidade mínima recomendada de 2 litros diários."
    )

    pdf.subtitulo("1.2 O Problema")
    pdf.texto(
        "A rotina agitada do dia a dia faz com que muitas pessoas simplesmente esqueçam de beber água. "
        "Aplicativos tradicionais de hidratação exigem que o usuário abra o app e registre manualmente "
        "cada copo, o que gera atrito e leva ao abandono. A necessidade de interação constante com "
        "a interface torna o processo tedioso e incompatível com rotinas dinâmicas."
    )

    pdf.subtitulo("1.3 Público-Alvo")
    pdf.texto(
        "Estudantes, trabalhadores de escritório, profissionais de saúde e qualquer pessoa que "
        "deseje manter um acompanhamento prático do consumo diário de água sem a necessidade de "
        "interagir manualmente com o aplicativo a cada registro."
    )

    pdf.subtitulo("1.4 Pesquisa de Mercado")
    pdf.texto(
        "Aplicativos como \"Drink Water Reminder\" e \"WaterMinder\" são populares, mas dependem "
        "exclusivamente de registro manual ou lembretes passivos. Nenhum dos concorrentes utiliza "
        "sensores de movimento como mecanismo de registro, o que representa um diferencial "
        "significativo do Water Shake. A gamificação por gesto torna a hidratação uma ação "
        "intuitiva e praticamente automática."
    )

    # ========== 2. SOLUÇÃO ==========
    pdf.add_page()
    pdf.titulo_secao("2", "Solução Proposta")

    pdf.subtitulo("2.1 Visão Geral")
    pdf.texto(
        "O Water Shake é um aplicativo Android nativo que transforma o gesto natural de agitar "
        "o celular (shake) em um registro de consumo de água. Ao invés de abrir o app e clicar "
        "em botões, o usuário simplesmente agita o dispositivo — seja com o app aberto ou em "
        "segundo plano — e o consumo é registrado automaticamente."
    )

    pdf.subtitulo("2.2 Diferenciais")
    pdf.bullet_bold("Registro por gesto", "Shake do celular detectado pelo acelerômetro elimina a necessidade de interação manual com a tela.")
    pdf.bullet_bold("Modo contínuo", "Foreground Service monitora o acelerômetro mesmo com o app em segundo plano, exibindo notificação interativa para confirmação.")
    pdf.bullet_bold("Dois modos de registro", "Copo (200ml fixo) ou Garrafa (volume personalizável de 50ml a 5000ml).")
    pdf.bullet_bold("Meta diária personalizável", "O usuário define sua meta de hidratação entre 500ml e 10.000ml.")
    pdf.bullet_bold("Feedback tátil", "Vibração do dispositivo confirma cada registro sem necessidade visual.")
    pdf.bullet_bold("Reset automático", "O progresso é zerado automaticamente à meia-noite a cada novo dia.")

    pdf.subtitulo("2.3 Definição de MVP")
    pdf.texto(
        "O MVP (Minimum Viable Product) do Water Shake foi definido com as funcionalidades essenciais "
        "para validar a proposta: detecção de shake via acelerômetro, registro de consumo com persistência "
        "local, indicador visual de progresso, modo contínuo com Foreground Service e notificações interativas. "
        "Funcionalidades como sincronização em nuvem, histórico semanal e integração com Google Fit "
        "foram planejadas para versões futuras."
    )

    # ========== 3. REQUISITOS ==========
    pdf.add_page()
    pdf.titulo_secao("3", "Requisitos")

    pdf.subtitulo("3.1 Requisitos Funcionais")

    rf = [
        ("RF01", "O app deve detectar agitação via acelerômetro e registrar consumo de água."),
        ("RF02", "O app deve exibir progresso diário de hidratação em indicador circular."),
        ("RF03", "O app deve permitir dois modos de registro: copo (200ml) e garrafa (customizável)."),
        ("RF04", "O app deve permitir configuração da meta diária pelo usuário (500-10.000ml)."),
        ("RF05", "O app deve funcionar em segundo plano via Foreground Service."),
        ("RF06", "O app deve exibir notificação interativa ao detectar shake em segundo plano."),
        ("RF07", "O app deve fornecer feedback tátil (vibração) ao registrar consumo."),
        ("RF08", "O app deve resetar o progresso automaticamente a cada novo dia."),
        ("RF09", "O app deve exibir estatísticas: copos/garrafas consumidos e horário do último registro."),
        ("RF10", "O app deve permitir reset manual do progresso diário."),
    ]

    pdf.tabela_2col(
        ["ID", "Descrição"],
        rf,
        col1_w=20, col2_w=170
    )

    pdf.subtitulo("3.2 Requisitos Não Funcionais")

    rnf = [
        ("RNF01", "O app deve seguir as diretrizes do Material Design 3."),
        ("RNF02", "O app deve ser compatível com Android 8.0+ (API 26)."),
        ("RNF03", "A detecção de shake deve ter cooldown de 2s para evitar registros duplicados."),
        ("RNF04", "O threshold do acelerômetro (12.0 m/s²) deve evitar falsos positivos."),
        ("RNF05", "O app deve solicitar permissões em runtime (POST_NOTIFICATIONS)."),
        ("RNF06", "A persistência deve usar SharedPreferences para dados leves."),
        ("RNF07", "O Foreground Service deve usar START_STICKY para resiliência."),
        ("RNF08", "O app deve suportar modo escuro (Day/Night themes)."),
    ]

    pdf.tabela_2col(
        ["ID", "Descrição"],
        rnf,
        col1_w=20, col2_w=170
    )

    # ========== 4. PROTOTIPAÇÃO ==========
    pdf.add_page()
    pdf.titulo_secao("4", "Prototipação")

    pdf.texto(
        "A prototipação foi realizada com wireframes de média fidelidade, focando na organização "
        "dos elementos de interface conforme as diretrizes do Material Design 3. Os wireframes "
        "representam as três telas/interações principais do aplicativo."
    )

    pdf.subtitulo("4.1 Tela Principal")
    pdf.texto(
        "A tela principal concentra todas as funcionalidades em um layout vertical com scroll, "
        "organizado em cards temáticos. O indicador circular de progresso é o elemento central, "
        "exibindo o consumo atual, a meta e a porcentagem de conclusão."
    )

    # Inserir wireframe tela principal
    wireframe1 = os.path.join(BASE_DIR, "wireframe_tela_principal.png")
    if os.path.exists(wireframe1):
        img_w = 70
        x_center = (210 - img_w) / 2
        pdf.image(wireframe1, x=x_center, w=img_w)
        pdf.ln(5)
        pdf.set_font("Segoe", "I", 9)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 5, "Figura 1 - Wireframe da tela principal do Water Shake", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

    pdf.add_page()
    pdf.subtitulo("4.2 Sistema de Notificações")
    pdf.texto(
        "O modo contínuo utiliza dois tipos de notificação: uma persistente (Foreground Service) "
        "mostrando o progresso, e uma interativa quando o shake é detectado em segundo plano, "
        "permitindo ao usuário confirmar o registro sem abrir o app."
    )

    wireframe2 = os.path.join(BASE_DIR, "wireframe_notificacao.png")
    if os.path.exists(wireframe2):
        img_w = 120
        x_center = (210 - img_w) / 2
        pdf.image(wireframe2, x=x_center, w=img_w)
        pdf.ln(5)
        pdf.set_font("Segoe", "I", 9)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 5, "Figura 2 - Wireframe do sistema de notificações", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

    pdf.subtitulo("4.3 Diálogo de Meta Diária")
    pdf.texto(
        "O diálogo de configuração da meta diária utiliza MaterialAlertDialog, permitindo ao "
        "usuário personalizar sua meta de hidratação. O campo aceita valores entre 500ml e 10.000ml."
    )

    wireframe3 = os.path.join(BASE_DIR, "wireframe_dialog_meta.png")
    if os.path.exists(wireframe3):
        img_w = 70
        x_center = (210 - img_w) / 2
        pdf.image(wireframe3, x=x_center, w=img_w)
        pdf.ln(5)
        pdf.set_font("Segoe", "I", 9)
        pdf.set_text_color(120, 120, 120)
        pdf.cell(0, 5, "Figura 3 - Wireframe do diálogo de definição de meta diária", align="C", new_x="LMARGIN", new_y="NEXT")
        pdf.ln(5)

    # ========== 5. ARQUITETURA ==========
    pdf.add_page()
    pdf.titulo_secao("5", "Arquitetura do Aplicativo")

    pdf.subtitulo("5.1 Visão Geral da Arquitetura")
    pdf.texto(
        "O Water Shake segue uma arquitetura baseada em componentes Android, com comunicação "
        "entre camadas via SharedPreferences e BroadcastReceiver. A separação de responsabilidades "
        "é garantida por quatro classes principais, cada uma com um papel bem definido."
    )

    pdf.tabela_2col(
        ["Componente", "Responsabilidade"],
        [
            ("MainActivity", "UI principal, detecção de shake em modo direto, gerenciamento de preferências"),
            ("WaterShakeService", "Foreground Service, monitoramento em segundo plano, notificações"),
            ("NotificationActionReceiver", "BroadcastReceiver, processamento de ações de notificação"),
            ("WaterConstants", "Constantes centralizadas, métodos utilitários compartilhados"),
        ],
        col1_w=60, col2_w=130
    )

    pdf.subtitulo("5.2 Diagrama de Componentes")
    pdf.texto(
        "O fluxo de dados segue o seguinte padrão:\n\n"
        "1. MODO DIRETO (Serviço OFF):\n"
        "   Acelerômetro → MainActivity.onSensorChanged() → onShakeDetected() → SharedPreferences → updateUI()\n\n"
        "2. MODO CONTÍNUO (Serviço ON):\n"
        "   Acelerômetro → WaterShakeService.onSensorChanged() → showShakeNotification()\n"
        "   → Usuário clica → NotificationActionReceiver.onReceive() → SharedPreferences\n"
        "   → prefsListener na MainActivity → updateUI()"
    )

    pdf.subtitulo("5.3 Persistência de Dados")
    pdf.texto(
        "O aplicativo utiliza SharedPreferences como mecanismo de persistência leve, adequado "
        "para dados simples como o consumo diário. A tabela abaixo detalha as chaves utilizadas:"
    )

    pdf.tabela_2col(
        ["Chave", "Descrição"],
        [
            ("current_ml", "Mililitros consumidos no dia atual"),
            ("last_date", "Data do último registro (yyyy-MM-dd)"),
            ("last_time", "Horário do último registro (HH:mm)"),
            ("daily_goal", "Meta diária personalizada (padrão: 2000ml)"),
            ("registration_mode", "Modo de registro: 'cup' ou 'bottle'"),
            ("bottle_size", "Tamanho da garrafa em ml (padrão: 500ml)"),
            ("service_enabled", "Estado do Foreground Service"),
        ],
        col1_w=50, col2_w=140
    )

    pdf.subtitulo("5.4 Ciclo de Vida")
    pdf.texto(
        "A MainActivity gerencia o ciclo de vida do sensor de acordo com o modo de operação:\n"
        "- onResume(): Registra o listener do acelerômetro (apenas se serviço OFF) e observa mudanças em SharedPreferences.\n"
        "- onPause(): Desregistra o listener do sensor e para de observar SharedPreferences.\n\n"
        "O WaterShakeService utiliza START_STICKY, garantindo que o sistema reinicie o serviço "
        "caso ele seja encerrado por falta de memória."
    )

    # ========== 6. SENSORES ==========
    pdf.add_page()
    pdf.titulo_secao("6", "Uso de Sensores e Recursos Nativos")

    pdf.subtitulo("6.1 Acelerômetro (TYPE_ACCELEROMETER)")
    pdf.texto(
        "O sensor principal do Water Shake é o acelerômetro, utilizado para detectar o gesto de "
        "shake (agitação) do dispositivo. O acelerômetro mede a aceleração nos três eixos "
        "(X, Y, Z) em m/s², incluindo a força da gravidade."
    )

    pdf.subtitulo("6.2 Algoritmo de Detecção de Shake")
    pdf.texto(
        "O algoritmo calcula a magnitude total da aceleração usando a fórmula euclidiana:\n\n"
        "    magnitude = √(x² + y² + z²)\n\n"
        "A gravidade terrestre (~9.8 m/s²) sempre contribui para a magnitude. O threshold "
        "de 12.0 m/s² garante que apenas movimentos intencionais sejam detectados (margem de "
        "~2.2 m/s² acima da gravidade). Um cooldown de 2 segundos entre detecções evita registros "
        "duplicados causados por um único gesto mais longo."
    )

    pdf.subtitulo("6.3 Vibrador (Haptic Feedback)")
    pdf.texto(
        "O vibrador do dispositivo é utilizado como feedback tátil, confirmando ao usuário que "
        "o shake foi detectado e o registro realizado. São utilizadas vibrações de 200ms "
        "(detecção direta) e 300ms (confirmação via notificação)."
    )

    pdf.subtitulo("6.4 Permissões Utilizadas")

    pdf.tabela_2col(
        ["Permissão", "Finalidade"],
        [
            ("VIBRATE", "Feedback tátil ao detectar shake"),
            ("FOREGROUND_SERVICE", "Execução do serviço em primeiro plano"),
            ("FOREGROUND_SERVICE_HEALTH", "Tipo 'health' do FGS (API 34+)"),
            ("HIGH_SAMPLING_RATE_SENSORS", "Acesso ao acelerômetro em alta taxa"),
            ("POST_NOTIFICATIONS", "Exibir notificações (API 33+, runtime)"),
        ],
        col1_w=70, col2_w=120
    )

    pdf.subtitulo("6.5 Canais de Notificação")
    pdf.texto(
        "O Android 8.0+ exige a criação de canais de notificação. O Water Shake utiliza dois canais:\n"
        "- water_shake_service (IMPORTANCE_LOW): Notificação persistente e silenciosa do Foreground Service.\n"
        "- water_shake_detection (IMPORTANCE_LOW): Notificações interativas de shake detectado, sem som."
    )

    # ========== 7. MATERIAL DESIGN ==========
    pdf.add_page()
    pdf.titulo_secao("7", "Material Design e Interface")

    pdf.subtitulo("7.1 Componentes Material Design 3 Utilizados")

    pdf.tabela_2col(
        ["Componente", "Uso no App"],
        [
            ("CircularProgressIndicator", "Indicador de progresso de hidratação (220dp)"),
            ("MaterialCardView", "Cards de configuração e estatísticas"),
            ("MaterialButtonToggleGroup", "Seletor de modo copo/garrafa"),
            ("MaterialButton", "Botões de toggle (outlined style)"),
            ("MaterialSwitch", "Toggle do modo contínuo"),
            ("TextInputLayout", "Campo de tamanho da garrafa com sufixo 'ml'"),
            ("TextInputEditText", "Input numérico dentro do TextInputLayout"),
            ("FloatingActionButton", "Botão de reset do progresso"),
            ("MaterialAlertDialogBuilder", "Diálogos de meta e confirmação de reset"),
            ("Snackbar", "Feedback contextual de ações"),
            ("NotificationCompat", "Notificações com estilo Material"),
        ],
        col1_w=70, col2_w=120
    )

    pdf.subtitulo("7.2 Paleta de Cores")
    pdf.texto(
        "A paleta foi pensada em torno do tema 'água', utilizando tons de azul que transmitem "
        "frescor e confiança:"
    )

    pdf.tabela_2col(
        ["Cor", "Código Hex"],
        [
            ("Primary (Azul)", "#2196F3"),
            ("Primary Dark", "#1976D2"),
            ("Primary Light", "#64B5F6"),
            ("Accent (Ciano)", "#03A9F4"),
            ("Background", "#F5FAFF"),
            ("Card Background", "#E3F2FD"),
        ],
        col1_w=70, col2_w=120
    )

    pdf.subtitulo("7.3 Princípios de UX/UI Aplicados")
    pdf.bullet_bold("Hierarquia visual", "O indicador circular de progresso ocupa a posição central, sendo o primeiro elemento que o usuário enxerga.")
    pdf.bullet_bold("Feedback imediato", "Cada ação (shake, toggle, reset) fornece feedback visual (Snackbar, atualização de UI) e tátil (vibração).")
    pdf.bullet_bold("Minimização de atrito", "O registro por gesto elimina a necessidade de navegar por menus ou clicar em botões.")
    pdf.bullet_bold("Consistência", "Todos os componentes seguem o Material Design 3 com tema unificado.")
    pdf.bullet_bold("Acessibilidade", "Content descriptions em todas as imagens, tamanhos adequados de texto e suporte a modo escuro.")

    # ========== 8. CÓDIGO-FONTE ==========
    pdf.add_page()
    pdf.titulo_secao("8", "Código-Fonte Comentado")

    pdf.texto(
        "A seguir, são apresentados os principais arquivos do projeto com seus comentários. "
        "O código-fonte completo está disponível no repositório GitHub do projeto."
    )

    # WaterConstants.java
    pdf.subtitulo("8.1 WaterConstants.java - Constantes compartilhadas")
    pdf.texto(
        "Centraliza todas as constantes utilizadas pelos componentes do aplicativo, evitando "
        "duplicação e garantindo consistência entre MainActivity, WaterShakeService e "
        "NotificationActionReceiver."
    )
    try:
        code = ler_arquivo("app/src/main/java/com/example/atvdparcial/WaterConstants.java")
        pdf.codigo("WaterConstants.java", code)
    except:
        pdf.texto("[Arquivo não encontrado]")

    # MainActivity.java
    pdf.add_page()
    pdf.subtitulo("8.2 MainActivity.java - Tela principal e detecção direta")
    pdf.texto(
        "Activity principal que gerencia a interface do usuário, a detecção de shake em modo direto "
        "e as configurações do aplicativo. Implementa SensorEventListener para o acelerômetro."
    )
    try:
        code = ler_arquivo("app/src/main/java/com/example/atvdparcial/MainActivity.java")
        pdf.codigo("MainActivity.java", code)
    except:
        pdf.texto("[Arquivo não encontrado]")

    # WaterShakeService.java
    pdf.add_page()
    pdf.subtitulo("8.3 WaterShakeService.java - Serviço em segundo plano")
    pdf.texto(
        "Foreground Service que monitora o acelerômetro quando o app está em segundo plano. "
        "Utiliza START_STICKY para resiliência e exibe notificações interativas."
    )
    try:
        code = ler_arquivo("app/src/main/java/com/example/atvdparcial/WaterShakeService.java")
        pdf.codigo("WaterShakeService.java", code)
    except:
        pdf.texto("[Arquivo não encontrado]")

    # NotificationActionReceiver.java
    pdf.add_page()
    pdf.subtitulo("8.4 NotificationActionReceiver.java - Receptor de ações")
    pdf.texto(
        "BroadcastReceiver que processa a ação de registrar água a partir da notificação. "
        "Atualiza SharedPreferences, cancela a notificação de shake e atualiza a notificação do serviço."
    )
    try:
        code = ler_arquivo("app/src/main/java/com/example/atvdparcial/NotificationActionReceiver.java")
        pdf.codigo("NotificationActionReceiver.java", code)
    except:
        pdf.texto("[Arquivo não encontrado]")

    # AndroidManifest.xml
    pdf.add_page()
    pdf.subtitulo("8.5 AndroidManifest.xml - Manifesto do aplicativo")
    pdf.texto(
        "Declara as permissões, componentes (Activity, Service, Receiver) e features de hardware "
        "utilizados pelo aplicativo."
    )
    try:
        code = ler_arquivo("app/src/main/AndroidManifest.xml")
        pdf.codigo("AndroidManifest.xml", code)
    except:
        pdf.texto("[Arquivo não encontrado]")

    # ========== 9. TESTES ==========
    pdf.add_page()
    pdf.titulo_secao("9", "Testes e Validação")

    pdf.subtitulo("9.1 Testes Funcionais Realizados")

    testes = [
        ("Detecção de shake (modo direto)", "Agitar o dispositivo com o app aberto e verificar registro e atualização da UI.", "Aprovado"),
        ("Detecção de shake (modo contínuo)", "Ativar serviço, minimizar app, agitar e verificar notificação interativa.", "Aprovado"),
        ("Registro via notificação", "Clicar no botão da notificação e verificar atualização do progresso.", "Aprovado"),
        ("Toggle copo/garrafa", "Alternar entre modos e verificar mudança na quantidade registrada.", "Aprovado"),
        ("Personalização de garrafa", "Definir tamanho customizado (ex: 750ml) e verificar registro correto.", "Aprovado"),
        ("Meta diária personalizada", "Alterar meta e verificar indicador de progresso atualizado.", "Aprovado"),
        ("Reset diário automático", "Simular mudança de data e verificar que progresso é zerado.", "Aprovado"),
        ("Reset manual", "Clicar no FAB e confirmar reset, verificar progresso zerado.", "Aprovado"),
        ("Permissão de notificação", "Negar permissão e verificar que switch volta ao estado OFF.", "Aprovado"),
        ("Cooldown de shake", "Agitar rapidamente e verificar que apenas 1 registro é feito a cada 2s.", "Aprovado"),
    ]

    # Tabela de 3 colunas para testes
    pdf.set_font("Segoe", "B", 9)
    pdf.set_fill_color(33, 150, 243)
    pdf.set_text_color(255, 255, 255)
    pdf.cell(50, 8, "Caso de Teste", border=1, fill=True, align="C")
    pdf.cell(110, 8, "Procedimento", border=1, fill=True, align="C")
    pdf.cell(30, 8, "Resultado", border=1, fill=True, align="C")
    pdf.ln()

    pdf.set_font("Segoe", "", 8)
    pdf.set_text_color(40, 40, 40)
    fill = False
    for nome, proc, result in testes:
        if pdf.get_y() > 260:
            pdf.add_page()
        if fill:
            pdf.set_fill_color(240, 248, 255)
        else:
            pdf.set_fill_color(255, 255, 255)

        # Calcular altura necessária
        h = 7
        pdf.cell(50, h, nome, border=1, fill=True)
        pdf.cell(110, h, proc, border=1, fill=True)
        pdf.set_text_color(0, 150, 0)
        pdf.cell(30, h, result, border=1, fill=True, align="C")
        pdf.set_text_color(40, 40, 40)
        pdf.ln()
        fill = not fill

    pdf.ln(5)

    pdf.subtitulo("9.2 Dispositivos Testados")
    pdf.texto(
        "O aplicativo foi testado nos seguintes dispositivos e ambientes:\n"
        "- Emulador Android Studio: Pixel 7 (API 34)\n"
        "- Dispositivo físico: Samsung Galaxy (Android 13)\n\n"
        "Todos os testes foram realizados com sucesso em ambos os ambientes."
    )

    # ========== 10. CONCLUSÃO ==========
    pdf.add_page()
    pdf.titulo_secao("10", "Conclusão")

    pdf.texto(
        "O Water Shake atende à proposta de desenvolver uma aplicação móvel Android funcional "
        "utilizando Material Design e sensores nativos do dispositivo. O uso do acelerômetro como "
        "mecanismo de registro de hidratação representa uma abordagem inovadora que reduz o atrito "
        "do usuário e promove uma experiência prática e intuitiva."
    )

    pdf.texto(
        "O projeto demonstrou a aplicação prática dos conceitos estudados na disciplina, incluindo: "
        "o ciclo de vida de Activities e Services, o uso de sensores nativos, o gerenciamento de "
        "permissões em runtime, a criação de Foreground Services com notificações interativas, "
        "e a implementação de interfaces seguindo o Material Design 3."
    )

    pdf.texto(
        "A arquitetura baseada em SharedPreferences como barramento de comunicação entre componentes "
        "mostrou-se eficiente para o escopo do MVP. A separação de constantes em uma classe dedicada "
        "(WaterConstants) garantiu consistência e facilidade de manutenção."
    )

    pdf.texto(
        "Para versões futuras, são planejadas as seguintes melhorias:\n"
        "- Histórico semanal/mensal de consumo com gráficos.\n"
        "- Sincronização em nuvem (Firebase).\n"
        "- Integração com Google Fit.\n"
        "- Widget na tela inicial.\n"
        "- Lembretes inteligentes baseados no padrão de consumo do usuário."
    )

    # ========== ANEXOS ==========
    pdf.add_page()
    pdf.titulo_secao("", "Anexos")

    pdf.subtitulo("Repositório GitHub")
    pdf.set_font("Segoe", "", 11)
    pdf.set_text_color(33, 150, 243)
    pdf.cell(0, 8, "https://github.com/sidneyjunr/water-shake", new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    pdf.set_text_color(40, 40, 40)
    pdf.subtitulo("Tecnologias Utilizadas")
    pdf.bullet_bold("Linguagem", "Java 11")
    pdf.bullet_bold("IDE", "Android Studio (AGP 9.1.0)")
    pdf.bullet_bold("SDK Mínimo", "API 26 (Android 8.0)")
    pdf.bullet_bold("SDK Alvo", "API 36 (Android 15)")
    pdf.bullet_bold("UI Framework", "Material Design 3 (com.google.android.material 1.13.0)")
    pdf.bullet_bold("Persistência", "SharedPreferences")
    pdf.bullet_bold("Sensor", "Acelerômetro (TYPE_ACCELEROMETER)")
    pdf.bullet_bold("Versionamento", "Git / GitHub")

    pdf.ln(5)
    pdf.subtitulo("Estrutura do Projeto")

    estrutura = """app/src/main/
├── AndroidManifest.xml
├── java/com/example/atvdparcial/
│   ├── MainActivity.java          (533 linhas)
│   ├── WaterShakeService.java     (322 linhas)
│   ├── NotificationActionReceiver.java (119 linhas)
│   └── WaterConstants.java        (126 linhas)
└── res/
    ├── layout/activity_main.xml   (405 linhas)
    ├── drawable/                   (ícones vetoriais)
    ├── values/                     (cores, strings, temas)
    └── values-night/               (tema escuro)"""

    pdf.set_font("Consolas", "", 8)
    pdf.set_text_color(30, 30, 30)
    for line in estrutura.split("\n"):
        pdf.set_fill_color(245, 245, 245)
        pdf.cell(190, 5, line, fill=True, new_x="LMARGIN", new_y="NEXT")

    # ========== SALVAR ==========
    output_path = os.path.join(BASE_DIR, "Relatorio_Tecnico_Water_Shake.pdf")
    pdf.output(output_path)
    print(f"Relatório gerado com sucesso: {output_path}")
    return output_path


if __name__ == "__main__":
    gerar_relatorio()
