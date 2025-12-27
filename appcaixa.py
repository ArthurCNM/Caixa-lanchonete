import tkinter as tk  # Importa a biblioteca principal do Tkinter para a criação da interface gráfica.
from tkinter import ttk, messagebox  # Importa widgets temáticos (ttk) e caixas de diálogo (messagebox) do Tkinter.
import json  # Importa a biblioteca para manipulação de arquivos no formato JSON.
from datetime import datetime  # Importa a classe datetime da biblioteca datetime para trabalhar com datas e horas.

# -----------------------------------------
# SISTEMA DE CAIXA PROFISSIONAL - TKINTER
# Com: Cadastro de produtos, vendas, histórico
# -----------------------------------------

ARQUIVO_PRODUTOS = "produtos.json"  # Define uma constante para o nome do arquivo que armazena os produtos.
ARQUIVO_VENDAS = "vendas.json"  # Define uma constante para o nome do arquivo que armazena as vendas.

class AppCaixa(tk.Tk):  # Define a classe principal da aplicação, que herda de tk.Tk para se tornar a janela principal.
    def __init__(self):  # Define o método construtor, que é executado quando um objeto da classe é criado.
        super().__init__()  # Chama o construtor da classe pai (tk.Tk) para inicializar a janela.
        self.title("Sistema de Caixa ")  # Define o texto que aparecerá na barra de título da janela.
        self.geometry("1600x900")  # Define as dimensões iniciais da janela (largura x altura em pixels).
        self.configure(bg="#f2f2f2")  # Configura a cor de fundo da janela principal.

        # Dados da aplicação
        self.produtos = self._carregar_arquivo(ARQUIVO_PRODUTOS)  # Carrega os produtos do arquivo JSON e armazena no atributo 'produtos'.
        self.vendas = self._carregar_arquivo(ARQUIVO_VENDAS)  # Carrega as vendas do arquivo JSON e armazena no atributo 'vendas'.
        self.pedido_atual = []  # Inicializa uma lista vazia para armazenar os itens da venda que está sendo realizada.

        self._criar_widgets()  # Chama o método responsável por criar todos os componentes da interface gráfica.
        self._popular_listas_iniciais()  # Chama o método para preencher as listas e tabelas com os dados já existentes.

    # ----------------------
    # Funções de arquivo
    # ----------------------
    def _carregar_arquivo(self, nome):  # Define um método para carregar dados de um arquivo JSON.
        try:  # Inicia um bloco de código que pode gerar exceções (erros).
            with open(nome, "r", encoding="utf-8") as f:  # Abre o arquivo especificado em modo de leitura ('r') com codificação UTF-8.
                return json.load(f)  # Lê o conteúdo do arquivo JSON e o converte para um objeto Python (dicionário ou lista).
        except (FileNotFoundError, json.JSONDecodeError):  # Captura os erros se o arquivo não for encontrado ou se o conteúdo não for um JSON válido.
            return {}  # Retorna um dicionário vazio para que a aplicação continue funcionando sem quebrar.

    def _salvar_arquivo(self, nome, dado):  # Define um método para salvar dados em um arquivo JSON.
        with open(nome, "w", encoding="utf-8") as f:  # Abre o arquivo especificado em modo de escrita ('w'), criando-o se não existir.
            json.dump(dado, f, indent=4, ensure_ascii=False)  # Converte o objeto Python 'dado' para JSON e o escreve no arquivo, com formatação legível.

    def _popular_listas_iniciais(self):  # Define um método para carregar os dados iniciais nas listas da interface.
        self.atualizar_lista_produtos()  # Chama o método para exibir os produtos na tabela de cadastro.
        self.carregar_produtos_venda()  # Chama o método para carregar os produtos na lista de seleção da aba de vendas.
        self.atualizar_relatorio()  # Chama o método para exibir o histórico de vendas na tabela de relatórios.

    # ----------------------
    # Funções do sistema (Cadastro)
    # ----------------------
    def atualizar_lista_produtos(self):  # Define um método para atualizar a tabela (Treeview) de produtos.
        self.lista_produtos.delete(*self.lista_produtos.get_children())  # Limpa todos os itens atualmente na tabela de produtos.
        for nome, preco in self.produtos.items():  # Itera sobre cada par chave-valor (nome, preço) no dicionário de produtos.
            self.lista_produtos.insert("", "end", values=(nome, f"R$ {preco:.2f}"))  # Insere uma nova linha na tabela com o nome e o preço formatado.

    def adicionar_produto(self):  # Define o método que é executado ao clicar no botão "Adicionar" produto.
        nome = self.entry_nome.get()  # Obtém o texto digitado no campo de entrada do nome do produto.
        try:  # Inicia um bloco para tratar a conversão do preço.
            preco = float(self.entry_preco.get())  # Tenta converter o texto do campo de preço para um número de ponto flutuante.
        except ValueError:  # Se a conversão falhar (ex: texto não numérico), executa este bloco.
            messagebox.showerror("Erro", "Preço inválido!")  # Exibe uma caixa de diálogo de erro.
            return  # Interrompe a execução do método.

        if not nome:  # Verifica se o campo de nome do produto está vazio.
            messagebox.showwarning("Aviso", "Digite um nome!")  # Exibe uma caixa de diálogo de aviso.
            return  # Interrompe a execução do método.

        self.produtos[nome] = preco  # Adiciona ou atualiza o produto no dicionário 'produtos'.
        self._salvar_arquivo(ARQUIVO_PRODUTOS, self.produtos)  # Salva o dicionário de produtos atualizado no arquivo JSON.
        self.atualizar_lista_produtos()  # Atualiza a exibição da lista de produtos na interface.
        self.entry_nome.delete(0, tk.END)  # Limpa o campo de entrada do nome após a adição.
        self.entry_preco.delete(0, tk.END)  # Limpa o campo de entrada do preço após a adição.
        self.carregar_produtos_venda()  # Atualiza a lista de produtos disponíveis na aba de vendas.

    def remover_produto(self):  # Define o método para remover um produto selecionado.
        selecionado = self.lista_produtos.selection()  # Obtém o identificador do item selecionado na tabela de produtos.
        if not selecionado:  # Verifica se algum item foi realmente selecionado.
            messagebox.showwarning("Aviso", "Selecione um produto!")  # Se não, exibe um aviso.
            return  # E interrompe o método.

        if not messagebox.askyesno("Confirmar Remoção", "Tem certeza que deseja remover o produto selecionado?"):  # Exibe uma caixa de diálogo de confirmação.
            return  # Se o usuário clicar em "Não", interrompe o método.

        nome = self.lista_produtos.item(selecionado, "values")[0]  # Obtém o nome do produto a partir da linha selecionada.
        del self.produtos[nome]  # Remove o produto do dicionário 'produtos' usando o nome como chave.
        self._salvar_arquivo(ARQUIVO_PRODUTOS, self.produtos)  # Salva o estado atualizado dos produtos no arquivo.
        self.atualizar_lista_produtos()  # Atualiza a tabela de produtos na interface para refletir a remoção.
        self.carregar_produtos_venda()  # Atualiza também a lista de produtos na aba de vendas.

    # ----------------------
    # Módulo de Venda
    # ----------------------
    def carregar_produtos_venda(self):  # Define o método para popular a lista suspensa (Combobox) na aba de vendas.
        self.combo_venda_produto["values"] = list(self.produtos.keys())  # Define os valores do Combobox com a lista de nomes de produtos.

    def adicionar_item_venda(self):  # Define o método para adicionar um item ao pedido de venda atual.
        item = self.combo_venda_produto.get()  # Obtém o nome do produto selecionado no Combobox.
        if not item:  # Verifica se um produto foi selecionado.
            messagebox.showwarning("Aviso", "Selecione um produto!")  # Se não, exibe um aviso.
            return  # E interrompe o método.

        qtd = self.qtd_venda_var.get()  # Obtém a quantidade selecionada no Spinbox.
        preco = self.produtos[item]  # Busca o preço do produto selecionado no dicionário 'produtos'.
        total = preco * qtd  # Calcula o subtotal para este item (preço x quantidade).

        self.pedido_atual.append((item, qtd, total))  # Adiciona uma tupla com os dados do item à lista do pedido atual.
        self.lista_pedido.insert(tk.END, f"{item} x{qtd} - R$ {total:.2f}")  # Adiciona uma linha formatada na Listbox do pedido para visualização.
        self.atualizar_total_venda()  # Chama o método para recalcular e exibir o total da venda.

    def atualizar_total_venda(self):  # Define o método para atualizar o rótulo do valor total da venda.
        soma = sum(x[2] for x in self.pedido_atual)  # Soma o terceiro elemento (subtotal) de cada item na lista 'pedido_atual'.
        self.label_total_venda.config(text=f"Total: R$ {soma:.2f}")  # Atualiza o texto do rótulo com o valor total formatado.

    def finalizar_venda(self):  # Define o método para finalizar a venda atual.
        if not self.pedido_atual:  # Verifica se a lista do pedido está vazia.
            messagebox.showwarning("Aviso", "Nenhum item no pedido!")  # Se estiver, exibe um aviso.
            return  # E interrompe o método.

        total = sum(x[2] for x in self.pedido_atual)  # Calcula o valor total final da venda somando os subtotais.
        hora = datetime.now().strftime("%d/%m/%Y %H:%M:%S")  # Obtém a data e hora atuais e formata como uma string.

        self.vendas[hora] = {  # Cria um novo registro no dicionário 'vendas' usando a data/hora como chave única.
            "itens": self.pedido_atual,  # Armazena a lista de itens vendidos.
            "total": total  # Armazena o valor total da venda.
        }  # Fecha o dicionário da nova venda.

        self._salvar_arquivo(ARQUIVO_VENDAS, self.vendas)  # Salva o dicionário de vendas atualizado no arquivo JSON.
        messagebox.showinfo("Venda Finalizada", f"Total: R$ {total:.2f}")  # Exibe uma mensagem de sucesso com o total da venda.

        self.pedido_atual.clear()  # Limpa a lista do pedido atual para a próxima venda.
        self.lista_pedido.delete(0, tk.END)  # Limpa a Listbox de itens do pedido na interface.
        self.atualizar_total_venda()  # Reseta o rótulo do total para R$ 0.00.
        self.atualizar_relatorio()  # Atualiza a tabela de relatórios para incluir a nova venda.

    # ----------------------
    # Relatórios
    # ----------------------
    def atualizar_relatorio(self):  # Define o método para atualizar a tabela (Treeview) de relatórios de vendas.
        self.lista_relatorio.delete(*self.lista_relatorio.get_children())  # Limpa todos os itens existentes na tabela de relatórios.
        for data, info in self.vendas.items():  # Itera sobre cada venda registrada no dicionário 'vendas'.
            itens_vendidos = info.get('itens', [])  # Obtém a lista de itens da venda, retornando uma lista vazia se a chave 'itens' não existir.
            itens_str = ", ".join([f"{item[0]} x{item[1]}" for item in itens_vendidos])  # Cria uma string formatada com os itens e suas quantidades.
            self.lista_relatorio.insert("", "end", values=(data, itens_str, f"R$ {info['total']:.2f}"))  # Insere uma nova linha na tabela com data, itens e total da venda.

    # ----------------------
    # Interface Principal
    # ----------------------
    def _criar_widgets(self):  # Define o método que constrói a interface gráfica da aplicação.
        abas = ttk.Notebook(self)  # Cria um widget de abas (caderno) dentro da janela principal.
        abas.pack(expand=True, fill="both")  # Faz o widget de abas se expandir para preencher todo o espaço disponível.

        # =========================================
        # ABA 1 - CADASTRO DE PRODUTOS
        # =========================================
        aba_produtos = ttk.Frame(abas)  # Cria um frame (container) para a primeira aba.
        abas.add(aba_produtos, text="Cadastro de Produtos")  # Adiciona o frame ao sistema de abas com o título correspondente.

        frame_cad = tk.LabelFrame(aba_produtos, text="Novo Produto", padx=10, pady=10)  # Cria um frame com borda e título para o formulário de cadastro.
        frame_cad.pack(side="left", fill="y", padx=10, pady=10)  # Posiciona o frame do formulário à esquerda, preenchendo na vertical.

        tk.Label(frame_cad, text="Nome:").pack()  # Cria e posiciona um rótulo "Nome:" dentro do frame de cadastro.
        self.entry_nome = tk.Entry(frame_cad, width=25)  # Cria um campo de entrada de texto para o nome do produto.
        self.entry_nome.pack(pady=5)  # Posiciona o campo de entrada com um espaçamento vertical.

        tk.Label(frame_cad, text="Preço:").pack()  # Cria e posiciona um rótulo "Preço:" dentro do frame de cadastro.
        self.entry_preco = tk.Entry(frame_cad, width=25)  # Cria um campo de entrada de texto para o preço do produto.
        self.entry_preco.pack(pady=5)  # Posiciona o campo de entrada com um espaçamento vertical.

        btn_add_prod = tk.Button(frame_cad, text="Adicionar", command=self.adicionar_produto, bg="#4CAF50", fg="white")  # Cria o botão "Adicionar".
        btn_add_prod.pack(pady=5)  # Posiciona o botão com espaçamento vertical.

        btn_rm_prod = tk.Button(frame_cad, text="Remover Selecionado", command=self.remover_produto, bg="#d9534f", fg="white")  # Cria o botão "Remover Selecionado".
        btn_rm_prod.pack(pady=5)  # Posiciona o botão com espaçamento vertical.

        self.lista_produtos = ttk.Treeview(aba_produtos, columns=("nome", "preco"), show="headings", height=15)  # Cria a tabela (Treeview) para listar os produtos.
        self.lista_produtos.pack(side="right", fill="both", expand=True, padx=10, pady=10)  # Posiciona a tabela à direita, preenchendo o espaço restante.
        self.lista_produtos.heading("nome", text="Produto")  # Define o texto do cabeçalho da primeira coluna.
        self.lista_produtos.heading("preco", text="Preço")  # Define o texto do cabeçalho da segunda coluna.

        # =========================================
        # ABA 2 - VENDAS
        # =========================================
        aba_vendas = ttk.Frame(abas)  # Cria um frame para a segunda aba, de vendas.
        abas.add(aba_vendas, text="Realizar Venda")  # Adiciona o frame ao sistema de abas com seu título.

        frame_venda = tk.Frame(aba_vendas)  # Cria um frame para os controles de adição de item à venda.
        frame_venda.pack(side="left", fill="y", padx=10, pady=10)  # Posiciona o frame à esquerda da aba de vendas.

        tk.Label(frame_venda, text="Produto:").pack()  # Cria e posiciona o rótulo "Produto:".
        self.combo_venda_produto = ttk.Combobox(frame_venda, state="readonly", width=20)  # Cria uma lista suspensa (Combobox) para selecionar produtos.
        self.combo_venda_produto.pack(pady=5)  # Posiciona o Combobox com espaçamento vertical.

        self.qtd_venda_var = tk.IntVar(value=1)  # Cria uma variável do Tkinter para armazenar a quantidade, com valor inicial 1.
        tk.Label(frame_venda, text="Quantidade:").pack()  # Cria e posiciona o rótulo "Quantidade:".
        spin_qtd = tk.Spinbox(frame_venda, from_=1, to=50, textvariable=self.qtd_venda_var, width=5)  # Cria um campo numérico (Spinbox) para a quantidade.
        spin_qtd.pack(pady=5)  # Posiciona o Spinbox com espaçamento vertical.

        btn_add_venda = tk.Button(frame_venda, text="Adicionar Item", bg="#0275d8", fg="white", command=self.adicionar_item_venda)  # Cria o botão "Adicionar Item".
        btn_add_venda.pack(pady=10)  # Posiciona o botão com espaçamento vertical.

        self.lista_pedido = tk.Listbox(aba_vendas, width=40, height=15)  # Cria uma caixa de listagem para mostrar os itens do pedido atual.
        self.lista_pedido.pack(side="left", padx=20, pady=10)  # Posiciona a caixa de listagem à esquerda dos outros elementos.

        self.label_total_venda = tk.Label(aba_vendas, text="Total: R$ 0.00", font=("Arial", 16, "bold"))  # Cria um rótulo para exibir o total da venda.
        self.label_total_venda.pack(pady=10)  # Posiciona o rótulo do total com espaçamento vertical.

        btn_finalizar = tk.Button(aba_vendas, text="Finalizar Venda", bg="#5cb85c", fg="white", font=("Arial", 12), command=self.finalizar_venda)  # Cria o botão "Finalizar Venda".
        btn_finalizar.pack()  # Posiciona o botão.

        # =========================================
        # ABA 3 - RELATÓRIOS
        # =========================================
        aba_relatorios = ttk.Frame(abas)  # Cria um frame para a terceira aba, de relatórios.
        abas.add(aba_relatorios, text="Relatórios")  # Adiciona o frame ao sistema de abas com seu título.

        self.lista_relatorio = ttk.Treeview(aba_relatorios, columns=("data", "itens", "total"), show="headings", height=15)  # Cria a tabela para o histórico de vendas.
        self.lista_relatorio.pack(fill="both", expand=True, padx=10, pady=10)  # Posiciona a tabela para preencher todo o espaço da aba.
        self.lista_relatorio.heading("data", text="Data/Hora")  # Define o texto do cabeçalho da coluna de data.
        self.lista_relatorio.heading("itens", text="Itens")  # Define o texto do cabeçalho da coluna de itens.
        self.lista_relatorio.heading("total", text="Total da Venda")  # Define o texto do cabeçalho da coluna de total.