"""Demonstração do sistema: instâncias, polimorfismo, dunders e exceções."""

from concessionaria import Veiculo, Carro, Moto, Caminhonete, Cliente, Concessionaria


def titulo(texto: str) -> None:
    print(f"\n{'=' * 70}\n{texto}\n{'=' * 70}")


def main() -> None:
    titulo("1. Criando instâncias (10+ objetos)")
    veiculos = [
        Carro("ABC1D23", "Toyota", "Corolla", 2024, 145_000),
        Carro("QWE4567", "Honda", "Civic", 2022, 128_000, portas=4),
        Carro("RTY8F90", "Fiat", "Mobi", 2023, 62_000, portas=5),
        Moto("MOT1A11", "Honda", "CG 160", 2024, 17_500),
        Moto("BIK2B22", "Kawasaki", "Ninja 650", 2023, 52_000, cilindradas=649),
        Moto("YAM3C33", "Yamaha", "Fazer 250", 2022, 24_000, cilindradas=249),
        Caminhonete("HLX4D44", "Toyota", "Hilux SRX", 2024, 310_000, tracao_4x4=True),
        Caminhonete("STR5E55", "Fiat", "Strada", 2023, 105_000),
    ]
    clientes = [
        Cliente("davi duarte", "529.982.247-25", "davi@exemplo.com"),
        Cliente("Maria Souza", "111.444.777-35", "Maria.Souza@Exemplo.com.br"),
        Cliente("João Lima", "935.411.347-80", "joao.lima@exemplo.com"),
    ]
    loja = Concessionaria("DL Motors São Luís", veiculos)
    for obj in [*veiculos, *clientes, loja]:
        print(" ", obj)
    print(f"\nTotal de objetos criados: {len(veiculos) + len(clientes) + 1}")

    titulo("2. Polimorfismo: mesma chamada, respostas diferentes")
    for v in loja.estoque:
        print(f"  {v.tipo():<12} {v.modelo:<12} base R$ {v.preco_base:>11,.2f}"
              f" -> final R$ {v.calcular_preco_final():>11,.2f}"
              f" | IPVA R$ {v.calcular_ipva():>9,.2f}")

    titulo("3. Métodos especiais: __repr__, __eq__, __lt__, __len__")
    print("  repr:", repr(veiculos[6]))
    copia = Carro("ABC-1D23", "Toyota", "Corolla", 2024, 145_000)
    print("  Mesma placa é igual?", copia == veiculos[0])
    print("  Mobi < Corolla?", veiculos[2] < veiculos[0])
    print("  Mais barato:", min(loja.estoque))
    print("  Mais caro:  ", max(loja.estoque))
    print("  Veículos no estoque (len):", len(loja))
    print("  Isinstance Caminhonete é Carro?", isinstance(veiculos[6], Carro))

    titulo("4. Vendas (composição Venda -> Cliente + Veiculo)")
    loja.vender("HLX4D44", clientes[0], desconto=0.05)
    loja.vender("MOT1A11", clientes[1])
    loja.vender("RTY-8F90", clientes[2], desconto=0.02)
    for venda in sorted(loja.vendas, reverse=True):
        print(" ", venda)
    print(" ", loja)

    titulo("5. Tratamento de exceções (entradas inválidas)")
    casos = [
        ("Classe abstrata", lambda: Veiculo("AAA1111", "X", "Y", 2020, 1000)),
        ("Placa inválida", lambda: Carro("12345", "VW", "Gol", 2020, 40_000)),
        ("Preço negativo", lambda: Carro("AAA1A11", "VW", "Gol", 2020, -10)),
        ("Ano fora da faixa", lambda: Moto("AAA1A12", "Honda", "Biz", 1900, 9_000)),
        ("Portas inválidas", lambda: Carro("AAA1A13", "VW", "Up", 2020, 50_000, portas=7)),
        ("Cilindradas inválidas", lambda: Moto("AAA1A14", "Honda", "X", 2020, 9_000, cilindradas=10)),
        ("E-mail inválido", lambda: Cliente("Ana Paula", "529.982.247-25", "ana@@x")),
        ("CPF inválido", lambda: Cliente("Ana Paula", "123.456.789-00", "ana@x.com")),
        ("Desconto acima de 10%", lambda: loja.vender("ABC1D23", clientes[0], desconto=0.5)),
        ("Veículo já vendido", lambda: loja.vender("HLX4D44", clientes[1])),
        ("Placa duplicada", lambda: loja.adicionar_veiculo(copia)),
    ]
    for descricao, acao in casos:
        try:
            acao()
            print(f"  [?] {descricao}: nenhum erro (inesperado)")
        except (ValueError, TypeError, LookupError) as erro:
            print(f"  [OK] {descricao}: {type(erro).__name__} -> {erro}")

    titulo("6. Setter protegendo objeto já existente")
    carro = veiculos[1]
    try:
        carro.preco_base = 0
    except ValueError as erro:
        print(f"  Tentativa de zerar o preço bloqueada: {erro}")
    print(f"  Estado continua válido: {carro}")


if __name__ == "__main__":
    main()
