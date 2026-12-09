"""Cliente, Venda e Concessionaria (relações de composição)."""

from datetime import date
import re

from .veiculos import Veiculo

PADRAO_EMAIL = re.compile(r"^[\w.+-]+@[\w-]+(\.[\w-]+)+$")


class Cliente:
    """Pessoa que compra veículos na concessionária."""

    def __init__(self, nome: str, cpf: str, email: str):
        self.nome = nome
        self.cpf = cpf
        self.email = email

    @property
    def nome(self) -> str:
        """Nome com pelo menos 3 letras."""
        return self._nome

    @nome.setter
    def nome(self, valor: str) -> None:
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ValueError("O nome deve ter pelo menos 3 caracteres.")
        self._nome = valor.strip().title()

    @property
    def cpf(self) -> str:
        """CPF com 11 dígitos e dígitos verificadores válidos."""
        return self._cpf

    @cpf.setter
    def cpf(self, valor: str) -> None:
        digitos = re.sub(r"\D", "", str(valor))
        if not self._cpf_valido(digitos):
            raise ValueError(f"CPF inválido: {valor}")
        self._cpf = digitos

    @property
    def email(self) -> str:
        """E-mail no formato usuario@dominio.com."""
        return self._email

    @email.setter
    def email(self, valor: str) -> None:
        if not isinstance(valor, str) or not PADRAO_EMAIL.match(valor.strip()):
            raise ValueError(f"E-mail inválido: {valor}")
        self._email = valor.strip().lower()

    @staticmethod
    def _cpf_valido(cpf: str) -> bool:
        """Confere tamanho, repetição e os dois dígitos verificadores."""
        if len(cpf) != 11 or cpf == cpf[0] * 11:
            return False
        for i in (9, 10):
            soma = sum(int(cpf[n]) * (i + 1 - n) for n in range(i))
            digito = (soma * 10 % 11) % 10
            if digito != int(cpf[i]):
                return False
        return True

    @property
    def cpf_mascarado(self) -> str:
        """CPF parcialmente escondido, para exibição (LGPD)."""
        return f"***.{self.cpf[3:6]}.***-{self.cpf[9:]}"

    def __str__(self) -> str:
        return f"{self.nome} ({self.email}) - CPF {self.cpf_mascarado}"

    def __repr__(self) -> str:
        return f"Cliente(nome={self.nome!r}, cpf={self.cpf!r}, email={self.email!r})"

    def __eq__(self, outro: object) -> bool:
        if not isinstance(outro, Cliente):
            return NotImplemented
        return self.cpf == outro.cpf

    def __hash__(self) -> int:
        return hash(self.cpf)


class Venda:
    """Uma venda TEM um cliente e TEM um veículo (composição)."""

    DESCONTO_MAXIMO = 0.10

    def __init__(self, cliente: Cliente, veiculo: Veiculo, desconto: float = 0.0,
                 data: date | None = None):
        if not isinstance(cliente, Cliente):
            raise TypeError("A venda precisa de um Cliente.")
        if not isinstance(veiculo, Veiculo):
            raise TypeError("A venda precisa de um Veiculo.")
        self._cliente = cliente
        self._veiculo = veiculo
        self.desconto = desconto
        self._data = data if data is not None else date.today()

    @property
    def cliente(self) -> Cliente:
        """Cliente da venda (somente leitura)."""
        return self._cliente

    @property
    def veiculo(self) -> Veiculo:
        """Veículo vendido (somente leitura)."""
        return self._veiculo

    @property
    def data(self) -> date:
        """Data da venda (somente leitura)."""
        return self._data

    @property
    def desconto(self) -> float:
        """Desconto percentual entre 0 e 10% (0.0 a 0.10)."""
        return self._desconto

    @desconto.setter
    def desconto(self, valor: float) -> None:
        if not isinstance(valor, (int, float)) or not 0 <= valor <= self.DESCONTO_MAXIMO:
            raise ValueError(f"Desconto deve ficar entre 0% e {self.DESCONTO_MAXIMO:.0%}.")
        self._desconto = float(valor)

    @property
    def valor_total(self) -> float:
        """Preço final do veículo (polimórfico) com o desconto aplicado."""
        return round(self.veiculo.calcular_preco_final() * (1 - self.desconto), 2)

    def __str__(self) -> str:
        return (f"Venda {self.data:%d/%m/%Y}: {self.veiculo.marca} {self.veiculo.modelo} "
                f"para {self.cliente.nome} | desconto {self.desconto:.0%} "
                f"| total R$ {self.valor_total:,.2f}")

    def __repr__(self) -> str:
        return (f"Venda(cliente={self.cliente!r}, veiculo={self.veiculo!r}, "
                f"desconto={self.desconto}, data={self.data!r})")

    def __lt__(self, outra: "Venda") -> bool:
        if not isinstance(outra, Venda):
            return NotImplemented
        return self.valor_total < outra.valor_total


class Concessionaria:
    """A loja TEM um estoque de veículos e TEM uma lista de vendas."""

    def __init__(self, nome: str, estoque: list[Veiculo] | None = None):
        if not isinstance(nome, str) or not nome.strip():
            raise ValueError("O nome da concessionária não pode ser vazio.")
        self._nome = nome.strip()
        self._estoque: list[Veiculo] = []   # nunca lista como valor padrão
        self._vendas: list[Venda] = []
        for veiculo in estoque or []:
            self.adicionar_veiculo(veiculo)

    @property
    def nome(self) -> str:
        return self._nome

    @property
    def estoque(self) -> tuple[Veiculo, ...]:
        """Cópia imutável do estoque, para ninguém alterar a lista por fora."""
        return tuple(self._estoque)

    @property
    def vendas(self) -> tuple[Venda, ...]:
        return tuple(self._vendas)

    @property
    def faturamento(self) -> float:
        return round(sum(v.valor_total for v in self._vendas), 2)

    def adicionar_veiculo(self, veiculo: Veiculo) -> None:
        """Coloca um veículo no estoque, impedindo placas repetidas."""
        if not isinstance(veiculo, Veiculo):
            raise TypeError("Só é possível adicionar objetos Veiculo ao estoque.")
        if veiculo in self._estoque:
            raise ValueError(f"Já existe um veículo com a placa {veiculo.placa} no estoque.")
        self._estoque.append(veiculo)

    def vender(self, placa: str, cliente: Cliente, desconto: float = 0.0) -> Venda:
        """Registra a venda e retira o veículo do estoque."""
        placa = placa.strip().upper().replace("-", "")
        veiculo = next((v for v in self._estoque if v.placa == placa), None)
        if veiculo is None:
            raise LookupError(f"Veículo de placa {placa} não está no estoque.")
        venda = Venda(cliente, veiculo, desconto)
        self._estoque.remove(veiculo)
        self._vendas.append(venda)
        return venda

    def __len__(self) -> int:
        return len(self._estoque)

    def __str__(self) -> str:
        return (f"{self.nome}: {len(self)} veículos em estoque, "
                f"{len(self._vendas)} vendas, faturamento R$ {self.faturamento:,.2f}")

    def __repr__(self) -> str:
        return f"Concessionaria(nome={self.nome!r}, estoque={len(self)} itens)"
