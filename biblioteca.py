import sys
from abc import ABC, abstractmethod
from colorama import Fore, init

init(autoreset=True)

class ItemIndisponivelError(Exception):
    pass

class ItemNaoEmprestavelError(Exception):
    pass

class ItemBiblioteca(ABC):
    def __init__(self, titulo: str, autor: str, disponivel: bool = True):
        self.titulo = titulo
        self.autor = autor
        self.disponivel = disponivel

    @abstractmethod
    def info(self) -> str:
        pass

class Emprestavel(ABC):
    @abstractmethod
    def emprestar(self) -> None:
        pass

    @abstractmethod
    def devolver(self) -> None:
        pass

class Livro(ItemBiblioteca, Emprestavel):
    def __init__(self, titulo: str, autor: str):
        super().__init__(titulo, autor, disponivel=True)

    def emprestar(self):
        if not self.disponivel:
            raise ItemIndisponivelError(f"O item '{self.titulo}' não está disponível para empréstimo.")
        self.disponivel = False
        return True

    def devolver(self):
        self.disponivel = True

    def info(self) -> str:
        status = "Disponível" if self.disponivel else "Emprestado"
        return f"Livro: '{self.titulo}' de {self.autor} - Status: {status}"

class LivroFisico(Livro):
    def __init__(self, titulo: str, autor: str, estante: str):
        super().__init__(titulo, autor)
        self.estante = estante

    def info(self) -> str:
        status = "Disponível" if self.disponivel else "Emprestado"
        return f"Livro Físico: '{self.titulo}' de {self.autor} - Estante: {self.estante} - Status: {status}"

class LivroDigital(ItemBiblioteca):
    def __init__(self, titulo: str, autor: str, tamanho_mb: float):
        super().__init__(titulo, autor, disponivel=True)
        self.tamanho_mb = tamanho_mb

    def emprestar(self):
        raise ItemNaoEmprestavelError(f"'{self.titulo}' é um livro digital e não pode ser emprestado.")

    def devolver(self):
        raise ItemNaoEmprestavelError(f"'{self.titulo}' é um livro digital e não pode ser devolvido.")

    def info(self) -> str:
        return f"Livro Digital: '{self.titulo}' de {self.autor} - Tamanho: {self.tamanho_mb}MB"

class Usuario:
    def __init__(self, nome: str):
        self.nome = nome
        self._livros = []
        self.historico_emprestimos = []

    def pode_emprestar(self):
        return len(self._livros) < 3

    def emprestar_livro(self, livro: ItemBiblioteca):
        if not self.pode_emprestar():
            print(Fore.RED + f"{self.nome} já atingiu o limite de empréstimos de 3 livros.\n")
            return
        try:
            livro.emprestar()
            self._livros.append(livro)
            self.historico_emprestimos.append(livro)
            print(Fore.GREEN + f"{self.nome} emprestou o livro {livro.titulo} de ({livro.autor}).\n")
        except (ItemIndisponivelError, ItemNaoEmprestavelError) as e:
            print(Fore.RED + f"{e}\n")

    def devolver_livro(self, livro: ItemBiblioteca):
        if livro in self._livros:
            livro.devolver()
            self._livros.remove(livro)
            print(Fore.GREEN + f"{self.nome} devolveu o livro {livro.titulo} ({livro.autor}).\n")
        else:
            print(Fore.RED + f"{self.nome} não possui este livro emprestado.\n")

    def listar_livros(self):
        if not self._livros:
            print(Fore.RED + f"{self.nome} não possui livros emprestados.\n")
        else:
            print(Fore.GREEN + f"Livros emprestados por {self.nome}:")
            for livro in self._livros:
                print(Fore.GREEN + f"{livro.titulo} ({livro.autor})")

    def listar_historico(self):
        if not self.historico_emprestimos:
            print(Fore.RED + f"{self.nome} não tem histórico de empréstimos.\n")
        else:
            print(Fore.GREEN + f"Histórico de livros emprestados por {self.nome}:")
            for livro in self.historico_emprestimos:
                print(Fore.GREEN + f"{livro.titulo} ({livro.autor})")

class Biblioteca:
    def __init__(self):
        self._livros = []
        self._usuarios = []

    def cadastrar_livro(self, livro: ItemBiblioteca):
        self._livros.append(livro)
        print(Fore.GREEN + f"Livro '{livro.titulo}' de ({livro.autor}) cadastrado com sucesso.\n")

    def cadastrar_usuario(self, usuario: Usuario):
        self._usuarios.append(usuario)
        print(Fore.GREEN + f"Usuário '{usuario.nome}' cadastrado com sucesso.\n")

    def listar_livros_disponiveis(self):
        disponiveis = [livro for livro in self._livros if livro.disponivel]
        if not disponiveis:
            print(Fore.RED + "Nenhum livro disponível no momento.\n")
        else:
            print(Fore.GREEN + "Livros disponíveis:")
            for livro in disponiveis:
                print(Fore.GREEN + livro.info())

    def buscar_livro(self, titulo: str):
        for livro in self._livros:
            if livro.titulo.lower() == titulo.lower():
                return livro
        print(Fore.RED + f"Livro '{titulo}' não encontrado.\n")
        return None

    def remover_livro(self, titulo: str):
        livro = self.buscar_livro(titulo)
        if livro and livro.disponivel:
            self._livros.remove(livro)
            print(Fore.GREEN + f"Livro '{livro.titulo}' removido do acervo.\n")
        elif livro:
            print(Fore.RED + f"Não é possível remover o livro '{livro.titulo}' pois ele está emprestado.\n")
        else:
            print(Fore.RED + f"Livro '{titulo}' não encontrado.\n")

    def relatorio_emprestimos(self):
        print(Fore.GREEN + "Relatório de empréstimos atuais:")
        for usuario in self._usuarios:
            if usuario._livros:
                print(Fore.GREEN + f"{usuario.nome}:")
                for livro in usuario._livros:
                    print(Fore.GREEN + f"  - {livro.titulo} ({livro.autor})")
            else:
                print(Fore.RED + f"{usuario.nome} não tem livros emprestados.")

    def ranking_usuarios_ativos(self):
        ranking = sorted(self._usuarios, key=lambda u: len(u.historico_emprestimos), reverse=True)[:3]
        print(Fore.GREEN + "Ranking dos 3 usuários mais ativos:")
        for usuario in ranking:
            print(Fore.GREEN + f"{usuario.nome}: {len(usuario.historico_emprestimos)} livros emprestados.")

    def listar_usuarios(self):
        if not self._usuarios:
            print(Fore.RED + "Nenhum usuário cadastrado.\n")
            return
        print(Fore.GREEN + "Usuários cadastrados:")
        for usuario in self._usuarios:
            print(Fore.GREEN + f"{usuario.nome}")

    def buscar_usuario(self, nome: str):
        for usuario in self._usuarios:
            if usuario.nome.lower() == nome.lower():
                return usuario
        return None

def menu():
    print(Fore.BLUE + "\n===== Bem-vindo ao sistema bibliotecário =====\n")
    print(Fore.BLUE + "1 - Listar livros disponíveis")
    print(Fore.BLUE + "2 - Cadastrar livro físico")
    print(Fore.BLUE + "3 - Cadastrar livro digital")
    print(Fore.BLUE + "4 - Cadastrar usuário")
    print(Fore.BLUE + "5 - Emprestar livro")
    print(Fore.BLUE + "6 - Devolver livro")
    print(Fore.BLUE + "7 - Listar livros de um usuário")
    print(Fore.BLUE + "8 - Relatório Geral")
    print(Fore.BLUE + "9 - Remover livro do acervo")
    print(Fore.BLUE + "10 - Ranking de usuários mais ativos")
    print(Fore.BLUE + "11 - Listar usuários cadastrados")
    print(Fore.BLUE + "12 - Buscar usuário")
    print(Fore.RED + "0 - Sair do sistema")
    print(Fore.BLUE + "=============================================\n")

def main():
    biblioteca = Biblioteca()
    print(Fore.MAGENTA + "Cadastrando dados iniciais para que o sistema funcione\n")
    biblioteca.cadastrar_livro(LivroFisico("A arte da guerra", "Sun Tzu", "A3"))
    biblioteca.cadastrar_livro(LivroFisico("Seila", "Zezinho", "B1"))
    biblioteca.cadastrar_livro(LivroDigital("Pinóquio", "Gepeto", 2.5))
    usuario1 = Usuario("Alice")
    usuario2 = Usuario("Bob")
    usuario3 = Usuario("Gabriel")
    biblioteca.cadastrar_usuario(usuario1)
    biblioteca.cadastrar_usuario(usuario2)
    biblioteca.cadastrar_usuario(usuario3)
    while True:
        menu()
        try:
            opcao = int(input(Fore.BLUE + "Escolha uma das opções: "))
        except ValueError:
            print(Fore.RED + "Opção inválida, digite um número.\n")
            continue
        if opcao == 1:
            biblioteca.listar_livros_disponiveis()
        elif opcao == 2:
            titulo = input(Fore.BLUE + "Título: ").strip()
            autor = input(Fore.BLUE + "Autor: ").strip()
            estante = input(Fore.BLUE + "Estante: ").strip()
            biblioteca.cadastrar_livro(LivroFisico(titulo, autor, estante))
        elif opcao == 3:
            titulo = input(Fore.BLUE + "Título: ").strip()
            autor = input(Fore.BLUE + "Autor: ").strip()
            tamanho = float(input(Fore.BLUE + "Tamanho em MB: "))
            biblioteca.cadastrar_livro(LivroDigital(titulo, autor, tamanho))
        elif opcao == 4:
            nome = input(Fore.BLUE + "Nome do usuário: ").strip()
            if nome:
                biblioteca.cadastrar_usuario(Usuario(nome))
            else:
                print(Fore.RED + "Erro: nome do usuário não pode estar vazio.\n")
        elif opcao == 5:
            nome_usuario = input(Fore.BLUE + "Nome do usuário: ").strip()
            titulo_livro = input(Fore.BLUE + "Título do livro: ").strip()
            usuario = biblioteca.buscar_usuario(nome_usuario)
            livro = biblioteca.buscar_livro(titulo_livro)
            if usuario and livro:
                usuario.emprestar_livro(livro)
            else:
                print(Fore.RED + "Usuário ou livro não encontrado.\n")
        elif opcao == 6:
            nome_usuario = input(Fore.BLUE + "Nome do usuário: ").strip()
            titulo_livro = input(Fore.BLUE + "Título do livro: ").strip()
            usuario = biblioteca.buscar_usuario(nome_usuario)
            livro = biblioteca.buscar_livro(titulo_livro)
            if usuario and livro:
                usuario.devolver_livro(livro)
            else:
                print(Fore.RED + "Usuário ou livro não encontrado.\n")
        elif opcao == 7:
            nome_usuario = input(Fore.BLUE + "Nome do usuário: ").strip()
            usuario = biblioteca.buscar_usuario(nome_usuario)
            if usuario:
                usuario.listar_livros()
            else:
                print(Fore.RED + "Usuário não encontrado.\n")
        elif opcao == 8:
            biblioteca.relatorio_emprestimos()
        elif opcao == 9:
            titulo_livro = input(Fore.BLUE + "Título do livro: ").strip()
            biblioteca.remover_livro(titulo_livro)
        elif opcao == 10:
            biblioteca.ranking_usuarios_ativos()
        elif opcao == 11:
            biblioteca.listar_usuarios()
        elif opcao == 12:
            nome_usuario = input(Fore.BLUE + "Nome do usuário: ").strip()
            usuario = biblioteca.buscar_usuario(nome_usuario)
            if usuario:
                print(Fore.GREEN + f"Usuário encontrado: {usuario.nome}\n")
                usuario.listar_livros()
                usuario.listar_historico()
            else:
                print(Fore.RED + f"Usuário '{nome_usuario}' não encontrado.\n")
        elif opcao == 0:
            print(Fore.RED + "Saindo do sistema...")
            sys.exit()
        else:
            print(Fore.RED + "Opção inválida.\n")

if __name__ == "__main__":
    main()
