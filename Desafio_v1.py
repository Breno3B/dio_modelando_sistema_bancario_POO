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

    def _sacar(self, valor):
        if valor <= self._saldo and valor > 0:
            self._saldo -= valor
            return True

        return False

    def _depositar(self, valor):
        if valor > 0:
            self._saldo += valor
            return True

        return False


class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self._limite = limite
        self._limite_saques = limite_saques

    def _sacar(self, valor):
        if valor > self._limite:
            return False

        if self.historico.qtd_transacao(Saque) >= self._limite_saques:
            return False
        
        return super()._sacar(valor)


class Historico:
    def __init__(self):
        self._transacoes = []

    @property
    def transacoes(self):
        return tuple(self._transacoes)

    def adicionar_transacao(self, transacao):
        self._transacoes.append(transacao)

    def qtd_transacao(self, tipo_transacao):
        return len([t for t in self._transacoes if isinstance(t, tipo_transacao)])


class Transacao(ABC):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    @abstractmethod
    def _executar(self, conta: Conta) -> bool:
        pass

    def registrar(self, conta: Conta) -> bool:
        if self._executar(conta):
            conta.historico.adicionar_transacao(self)
            return True
        return False


class Deposito(Transacao):
    def _executar(self, conta: Conta) -> bool:
        return conta._depositar(self._valor)


class Saque(Transacao):
    def _executar(self, conta: Conta) -> bool:
        return conta._sacar(self._valor)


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

print("\n")
print("Número:", conta.numero)
print("Agência:", conta.agencia)
print("Saldo:", conta.saldo)
# print("Cliente associado:", conta.cliente is cliente)
# print("É uma conta:", isinstance(conta, Conta))
# print("É uma conta-corrente:", isinstance(conta, ContaCorrente))
print("\n")

# ==========================================
depositos = [Deposito(1000), Deposito(-100), Deposito(0)]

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
    Saque(50),
]

for saque in saques:
    resultado = cliente.realizar_transacao(conta, saque)
    print("Saque realizado:", resultado)
    print("Saldo:", conta.saldo)

print("\n")
print("Transações realizadas:")
print( "Depósitos:", conta.historico.qtd_transacao(Deposito))
print("Saques:", conta.historico.qtd_transacao(Saque))
print("\n")

print("Histórico de transações realizadas:")
for transacao in conta.historico.transacoes:
    print(
        f"Tipo: {type(transacao).__name__}, Valor: {transacao.valor}"
    )

