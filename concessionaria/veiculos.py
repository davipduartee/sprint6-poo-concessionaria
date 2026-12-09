"""Hierarquia de veículos: classe abstrata Veiculo e suas filhas."""

from abc import ABC, abstractmethod
import re

ANO_MINIMO = 1950
ANO_MAXIMO = 2027
PADRAO_PLACA = re.compile(r"^[A-Z]{3}\d[A-Z0-9]\d{2}$")  # ABC1234 ou Mercosul ABC1D23


class Veiculo(ABC):
    """Classe abstrata que define o contrato de qualquer veículo da loja."""

    def __init__(self, placa: str, marca: str, modelo: str, ano: int, preco_base: float):
        """Cria o veículo validando todos os dados pelos setters."""
        self.placa = placa
        self.marca = marca
        self.modelo = modelo
        self.ano = ano
        self.preco_base = preco_base

    # ---------- encapsulamento com @property ----------
    @property
    def placa(self) -> str:
        """Placa no padrão antigo (ABC1234) ou Mercosul (ABC1D23)."""
        return self._placa

    @placa.setter
    def placa(self, valor: str) -> None:
        if not isinstance(valor, str):
            raise TypeError("A placa deve ser texto.")
        valor = valor.strip().upper().replace("-", "")
        if not PADRAO_PLACA.match(valor):
            raise ValueError(f"Placa inválida: '{valor}'. Use ABC1234 ou ABC1D23.")
        self._placa = valor

    @property
    def marca(self) -> str:
        """Marca do fabricante (não pode ser vazia)."""
        return self._marca

    @marca.setter
    def marca(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("A marca não pode ser vazia.")
        self._marca = valor.strip()

    @property
    def modelo(self) -> str:
        """Nome do modelo (não pode ser vazio)."""
        return self._modelo

    @modelo.setter
    def modelo(self, valor: str) -> None:
        if not isinstance(valor, str) or not valor.strip():
            raise ValueError("O modelo não pode ser vazio.")
        self._modelo = valor.strip()

    @property
    def ano(self) -> int:
        """Ano de fabricação entre ANO_MINIMO e ANO_MAXIMO."""
        return self._ano

    @ano.setter
    def ano(self, valor: int) -> None:
        if not isinstance(valor, int) or isinstance(valor, bool):
            raise TypeError("O ano deve ser um número inteiro.")
        if not ANO_MINIMO <= valor <= ANO_MAXIMO:
            raise ValueError(f"Ano inválido: {valor}. Deve estar entre {ANO_MINIMO} e {ANO_MAXIMO}.")
        self._ano = valor

    @property
    def preco_base(self) -> float:
        """Preço de tabela; nunca pode ser zero ou negativo."""
        return self._preco_base

    @preco_base.setter
    def preco_base(self, valor: float) -> None:
        if not isinstance(valor, (int, float)) or isinstance(valor, bool):
            raise TypeError("O preço deve ser numérico.")
        if valor <= 0:
            raise ValueError("O preço base deve ser maior que zero.")
        self._preco_base = float(valor)

    # ---------- contrato abstrato (polimorfismo) ----------
    @abstractmethod
    def calcular_preco_final(self) -> float:
        """Preço final de venda; cada tipo de veículo calcula do seu jeito."""

    @abstractmethod
    def tipo(self) -> str:
        """Nome amigável do tipo de veículo."""

    # ---------- comportamento comum ----------
    def calcular_ipva(self, aliquota: float = 0.025) -> float:
        """IPVA anual estimado sobre o preço base (alíquota padrão do MA para carros)."""
        return round(self.preco_base * aliquota, 2)

    # ---------- métodos especiais ----------
    def __str__(self) -> str:
        return (f"{self.tipo()} {self.marca} {self.modelo} {self.ano} "
                f"| Placa {self.placa} | R$ {self.calcular_preco_final():,.2f}")

    def __repr__(self) -> str:
        return (f"{type(self).__name__}(placa={self.placa!r}, marca={self.marca!r}, "
                f"modelo={self.modelo!r}, ano={self.ano}, preco_base={self.preco_base})")

    def __eq__(self, outro: object) -> bool:
        """Dois veículos são iguais se têm a mesma placa."""
        if not isinstance(outro, Veiculo):
            return NotImplemented
        return self.placa == outro.placa

    def __hash__(self) -> int:
        return hash(self.placa)

    def __lt__(self, outro: "Veiculo") -> bool:
        """Permite ordenar veículos pelo preço final com sorted()."""
        if not isinstance(outro, Veiculo):
            return NotImplemented
        return self.calcular_preco_final() < outro.calcular_preco_final()


class Carro(Veiculo):
    """Carro de passeio. Taxa de documentação + 3% de preparação."""

    TAXA_DOCUMENTACAO = 1500.0

    def __init__(self, placa: str, marca: str, modelo: str, ano: int,
                 preco_base: float, portas: int = 4):
        super().__init__(placa, marca, modelo, ano, preco_base)
        self.portas = portas

    @property
    def portas(self) -> int:
        """Número de portas: 2, 3, 4 ou 5."""
        return self._portas

    @portas.setter
    def portas(self, valor: int) -> None:
        if valor not in (2, 3, 4, 5):
            raise ValueError("Um carro deve ter 2, 3, 4 ou 5 portas.")
        self._portas = valor

    def calcular_preco_final(self) -> float:
        return round(self.preco_base * 1.03 + self.TAXA_DOCUMENTACAO, 2)

    def tipo(self) -> str:
        return "Carro"

    def __str__(self) -> str:
        return super().__str__() + f" | {self.portas} portas"

    def __repr__(self) -> str:
        return super().__repr__()[:-1] + f", portas={self.portas})"


class Moto(Veiculo):
    """Motocicleta. Taxa fixa menor; motos acima de 500cc pagam 5% a mais."""

    TAXA_DOCUMENTACAO = 600.0

    def __init__(self, placa: str, marca: str, modelo: str, ano: int,
                 preco_base: float, cilindradas: int = 160):
        super().__init__(placa, marca, modelo, ano, preco_base)
        self.cilindradas = cilindradas

    @property
    def cilindradas(self) -> int:
        """Cilindrada do motor entre 50cc e 2500cc."""
        return self._cilindradas

    @cilindradas.setter
    def cilindradas(self, valor: int) -> None:
        if not isinstance(valor, int) or not 50 <= valor <= 2500:
            raise ValueError("Cilindradas devem ser um inteiro entre 50 e 2500.")
        self._cilindradas = valor

    def calcular_preco_final(self) -> float:
        adicional = 0.05 if self.cilindradas > 500 else 0.0
        return round(self.preco_base * (1 + adicional) + self.TAXA_DOCUMENTACAO, 2)

    def calcular_ipva(self, aliquota: float = 0.01) -> float:
        """Motos têm alíquota de IPVA menor (1%)."""
        return super().calcular_ipva(aliquota)

    def tipo(self) -> str:
        return "Moto"

    def __str__(self) -> str:
        return super().__str__() + f" | {self.cilindradas}cc"

    def __repr__(self) -> str:
        return super().__repr__()[:-1] + f", cilindradas={self.cilindradas})"


class Caminhonete(Carro):
    """Caminhonete (é um Carro). 4x4 adiciona R$ 8.000 ao preço final."""

    ADICIONAL_4X4 = 8000.0

    def __init__(self, placa: str, marca: str, modelo: str, ano: int,
                 preco_base: float, tracao_4x4: bool = False, portas: int = 4):
        super().__init__(placa, marca, modelo, ano, preco_base, portas)
        self.tracao_4x4 = tracao_4x4

    @property
    def tracao_4x4(self) -> bool:
        """Indica se a caminhonete tem tração 4x4."""
        return self._tracao_4x4

    @tracao_4x4.setter
    def tracao_4x4(self, valor: bool) -> None:
        if not isinstance(valor, bool):
            raise TypeError("tracao_4x4 deve ser True ou False.")
        self._tracao_4x4 = valor

    def calcular_preco_final(self) -> float:
        preco = super().calcular_preco_final()
        return round(preco + (self.ADICIONAL_4X4 if self.tracao_4x4 else 0), 2)

    def tipo(self) -> str:
        return "Caminhonete"

    def __str__(self) -> str:
        return super().__str__() + (" | 4x4" if self.tracao_4x4 else " | 4x2")

    def __repr__(self) -> str:
        return super().__repr__()[:-1] + f", tracao_4x4={self.tracao_4x4})"
