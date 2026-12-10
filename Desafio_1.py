from abc import ABC, abstractmethod


class Cliente:
    def __init__(self, endereco):
        self._endereco = endereco
        self._contas = []

    def realizar_transacao(self, conta, transacao):
        return transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self._contas.append(conta)


class PessoaFisica(Cliente):
    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self._nome = nome
        self._data_nascimento = data_nascimento
        self._cpf = cpf


class Conta:
    def __init__(self, numero, cliente):
        self._saldo = 0
        self._numero = numero
        self._agencia = "0001"
        self._cliente = cliente
        self._historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def cliente(self):
        return self._cliente

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def saldo(self):
        return self._saldo

    @property
    def historico(self):
        return self._historico

    def sacar(self, valor):
        if valor <= self._saldo and valor > 0:
            self._saldo -= valor
            return True

        return False

    def depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            return True

        return False


class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques
        self._saques_realizados = 0

    def sacar(self, valor):
        if valor > self._limite:
            return False

        if self._saques_realizados >= self._limite_saques:
            return False

        if not super().sacar(valor):
            return False

        self._saques_realizados += 1
        return True


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return tuple(self._transacoes)

    def adicionar_transacao(self, transacao):
        self._transacoes.append(transacao)


class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass


class Deposito(Transacao):
    def __init__(self, valor):
        self._valor = valor

    def registrar(self, conta):
        sucesso = conta.depositar(self._valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
        return sucesso


class Saque(Transacao):
    def __init__(self, valor):
        self._valor = valor

    def registrar(self, conta):
        sucesso = conta.sacar(self._valor)
        if sucesso:
            conta.historico.adicionar_transacao(self)
        return sucesso


# ==========================================
# TESTES DO SISTEMA BANCÁRIO
# ==========================================


cliente = PessoaFisica(
    nome="João Silva",
    data_nascimento="15/05/1990",
    cpf="12345678900",
    endereco="Belo Horizonte - MG",
)

# print(cliente)
# print(type(cliente))
# print(isinstance(cliente, Cliente))

# ==========================================

conta = ContaCorrente.nova_conta(cliente, numero=1)

cliente.adicionar_conta(conta)

# print("Número:", conta.numero)
# print("Agência:", conta.agencia)
# print("Saldo:", conta.saldo)
# print("Cliente associado:", conta.cliente is cliente)
# print("É uma conta:", isinstance(conta, Conta))
# print("É uma conta-corrente:", isinstance(conta, ContaCorrente))

# ==========================================
depositos = [Deposito(1000), Deposito(-100), Deposito(0)]
# deposito = Deposito(1000)

for deposito in depositos:
    resultado = cliente.realizar_transacao(conta, deposito)
    print("Depósito realizado:", resultado)
    print("Saldo:", conta.saldo)

# ==========================================

saques = [
    Saque(600),
    Saque(0),
    Saque(-50),
    Saque(500),
    Saque(200),
    Saque(400),
    Saque(100),
    Saque(50)
]

for saque in saques:
    resultado = cliente.realizar_transacao(conta, saque)
    print("Saque realizado:", resultado)
    print("Saldo:", conta.saldo)

print("\nTransações realizadas:")

print("Depósitos:", len([t for t in conta.historico.transacoes if isinstance(t, Deposito)]))

print("Saques:", len([t for t in conta.historico.transacoes if isinstance(t, Saque)]))


# -------------------------------------------------------

# print("Antes:", len(conta.historico.transacoes))

# conta.historico.transacoes.clear()

# print("Depois:", len(conta.historico.transacoes))
# print("Saldo:", conta.saldo)