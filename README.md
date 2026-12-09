# 🚗 Sistema de Concessionária: POO em Python (Desafio Sprint 6)

Sistema orientado a objetos que modela uma concessionária de carros e motos: estoque, clientes e vendas.
Usa classes abstratas, herança, polimorfismo, encapsulamento com `@property` e métodos especiais.

## Como executar

Requer Python 3.10 ou mais recente. Não depende de nenhuma biblioteca externa.

```bash
python main.py
```

## Estrutura

```
concessionaria/
├── __init__.py
├── veiculos.py         # Veiculo (abstrata), Carro, Moto, Caminhonete
└── pessoas_vendas.py   # Cliente, Venda, Concessionaria
main.py                 # demonstração completa
```

## Diagrama de classes

```mermaid
classDiagram
    class Veiculo {
        <<abstract>>
        -_placa: str
        -_marca: str
        -_modelo: str
        -_ano: int
        -_preco_base: float
        +calcular_preco_final()* float
        +tipo()* str
        +calcular_ipva(aliquota) float
        +__str__() str
        +__repr__() str
        +__eq__(outro) bool
        +__lt__(outro) bool
    }
    class Carro {
        -_portas: int
        +calcular_preco_final() float
        +tipo() str
    }
    class Moto {
        -_cilindradas: int
        +calcular_preco_final() float
        +calcular_ipva(aliquota) float
        +tipo() str
    }
    class Caminhonete {
        -_tracao_4x4: bool
        +calcular_preco_final() float
        +tipo() str
    }
    class Cliente {
        -_nome: str
        -_cpf: str
        -_email: str
        +cpf_mascarado: str
        +__eq__(outro) bool
    }
    class Venda {
        -_cliente: Cliente
        -_veiculo: Veiculo
        -_desconto: float
        -_data: date
        +valor_total: float
        +__lt__(outra) bool
    }
    class Concessionaria {
        -_nome: str
        -_estoque: list~Veiculo~
        -_vendas: list~Venda~
        +faturamento: float
        +adicionar_veiculo(veiculo)
        +vender(placa, cliente, desconto) Venda
        +__len__() int
    }

    Veiculo <|-- Carro
    Veiculo <|-- Moto
    Carro <|-- Caminhonete
    Venda o-- Cliente : tem um
    Venda o-- Veiculo : tem um
    Concessionaria o-- "0..*" Veiculo : estoque
    Concessionaria *-- "0..*" Venda : registra
```

## Decisões de modelagem

| Relação | Tipo | Por quê |
|---|---|---|
| `Carro`, `Moto` → `Veiculo` | **Herança** | Carro **é um** veículo. Placa, marca, modelo, ano, preço e as validações deles ficam na classe mãe, sem duplicar código. |
| `Caminhonete` → `Carro` | **Herança** | Caminhonete **é um** carro (tem portas, mesma taxa). Ela reaproveita o cálculo do carro com `super()` e soma o adicional do 4x4. |
| `Veiculo` abstrata | **ABC + `@abstractmethod`** | Não existe um "veículo genérico" à venda. A classe define o contrato (`calcular_preco_final`, `tipo`) que toda filha é obrigada a cumprir. |
| `Venda` → `Cliente` e `Veiculo` | **Composição** | Uma venda **tem um** cliente e **tem um** veículo. Venda não é um cliente, por isso herança não faria sentido aqui. |
| `Concessionaria` → estoque e vendas | **Composição** | A loja **tem** veículos e vendas. A lista é privada e é exposta só como `tuple`, para ninguém alterá-la por fora. |

Seguindo a dica do GoF ("prefira composição a herança"), usei herança apenas onde a relação é de fato "é um".

## Polimorfismo

A mesma chamada `calcular_preco_final()` dá um resultado diferente para cada tipo:

| Classe | Regra |
|---|---|
| `Carro` | preço base + 3% de preparação + R$ 1.500 de documentação |
| `Moto` | preço base + R$ 600; motos acima de 500cc pagam mais 5% |
| `Caminhonete` | regra do `Carro` (via `super()`) + R$ 8.000 se tiver 4x4 |

`calcular_ipva()` também é sobrescrito: moto usa alíquota de 1%, enquanto carro e caminhonete usam 2,5%.

```python
for v in loja.estoque:          # lista com Carro, Moto e Caminhonete
    print(v.tipo(), v.calcular_preco_final(), v.calcular_ipva())
```

## Validações com `@property`

Todo atributo é validado no setter, e o `__init__` também passa pelos setters. Assim nenhum objeto inválido chega a existir, nem na criação nem depois dela.

| Classe | Atributo | Regra |
|---|---|---|
| Veiculo | `placa` | padrão antigo `ABC1234` ou Mercosul `ABC1D23` (aceita hífen e letra minúscula) |
| Veiculo | `marca`, `modelo` | não podem ser vazios |
| Veiculo | `ano` | inteiro entre 1950 e 2027 |
| Veiculo | `preco_base` | numérico e maior que zero |
| Carro | `portas` | 2, 3, 4 ou 5 |
| Moto | `cilindradas` | inteiro entre 50 e 2500 |
| Caminhonete | `tracao_4x4` | precisa ser `bool` |
| Cliente | `nome` | pelo menos 3 caracteres (salvo em formato Título) |
| Cliente | `cpf` | 11 dígitos com dígitos verificadores válidos |
| Cliente | `email` | formato `usuario@dominio.ext` (salvo em minúsculas) |
| Venda | `desconto` | entre 0% e 10% |
| Venda | `cliente`, `veiculo`, `data` | somente leitura (property sem setter) |

## Métodos especiais

- `__str__`: texto amigável, presente em todas as classes.
- `__repr__`: representação técnica que permite recriar o objeto.
- `__eq__` / `__hash__`: veículos com a mesma placa são iguais, e clientes com o mesmo CPF também. Isso impede duplicatas no estoque.
- `__lt__`: ordena veículos pelo preço final e vendas pelo valor total, então `sorted()`, `min()` e `max()` funcionam direto.
- `__len__`: `len(loja)` devolve a quantidade de veículos em estoque.

## Exemplo de uso

```python
from concessionaria import Carro, Moto, Cliente, Concessionaria

loja = Concessionaria("DL Motors", [
    Carro("ABC1D23", "Toyota", "Corolla", 2024, 145_000),
    Moto("MOT1A11", "Honda", "CG 160", 2024, 17_500),
])
cliente = Cliente("Maria Souza", "111.444.777-35", "maria@exemplo.com")
venda = loja.vender("ABC1D23", cliente, desconto=0.05)
print(venda)   # Venda 09/12/2026: Toyota Corolla para Maria Souza | desconto 5% | total R$ ...

try:
    Carro("12345", "VW", "Gol", 2020, -1)
except ValueError as erro:
    print(erro)  # Placa inválida: '12345'. Use ABC1234 ou ABC1D23.
```

## O que o `main.py` demonstra

1. Criação de 12 objetos: 8 veículos, 3 clientes e 1 concessionária.
2. Polimorfismo, percorrendo uma lista com `Carro`, `Moto` e `Caminhonete`.
3. Os métodos especiais (`repr`, `==`, `<`, `min`/`max`, `len`).
4. Vendas ordenadas por valor, com o faturamento da loja.
5. 11 casos de entrada inválida tratados com `try/except`, incluindo a tentativa de instanciar a classe abstrata.
6. Um setter impedindo que um objeto já criado fique em estado inválido.
