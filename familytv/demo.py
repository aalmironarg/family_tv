import json

from familytv.motor import generar


def main():
    retos = [('cambios', 1, 17), ('serie', 2, 29), ('reparto', 3, 41)]
    fichas = [generar(tipo, nivel, semilla).publica() for tipo, nivel, semilla in retos]
    print(json.dumps(fichas, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
