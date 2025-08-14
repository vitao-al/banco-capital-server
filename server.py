import socket
import json
import time
import random
import datetime
import decimal

decimal.getcontext().prec = 10
database_path = "database/users.json"
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind(("127.0.0.1", 69))
server.listen(1)

print("Aguardando conexão...")
conn, addr = server.accept()
print(f"Conectado a {addr}")


def server_register_user(dados):
    numero_conta = ""
    for i in range(0, 8):
        numero_conta += str(random.randrange(0, 9))
    dados["numero_conta"] = numero_conta
    dados["saldo"] = "5000.000"
    try:
        with open(database_path, "r", encoding="utf-8") as db:
            user_list = json.load(db)
    except:
        user_list = []
    user_list.append(dados)
    with open(database_path, "w", encoding="utf-8") as db:
        json.dump(user_list, db, indent=4, ensure_ascii=False)


def server_check_user_database(data):
    user_in_database = False
    with open(database_path, "r", encoding="utf-8") as db:
        database_users = json.load(db)
        for users in database_users:
            if (data["cpf"] == users["cpf"]) and data["senha"] == users["senha"]:
                user_in_database = True
                user_index = database_users.index(users)
                break
            user_in_database = False

    if user_in_database == False:
        user_index = -1
        print("User is not in database!")
        print(user_in_database)
    conn.send(f"{user_in_database}".encode("utf-8"))
    time.sleep(1)
    conn.send(f"{user_index}".encode("utf-8"))
    pass


def server_search_client_info(data):
    with open(database_path, "r", encoding="utf-8") as db:
        database_users = json.load(db)
        user_info = database_users[int(data)]
        conn.send(json.dumps(user_info).encode("utf-8"))


def server_start_transference(data):
    # user_index, valor_transferencia, numero_conta
    transferencia_invalida = False
    user_in_database = False
    with open(database_path, "r", encoding="utf-8") as db:
        database_users = json.load(db)
        if decimal.Decimal(
            database_users[data["user_index"]]["saldo"]
        ) < decimal.Decimal(data["valor_transferencia"]):
            transferencia_invalida = True
        else:
            for users in database_users:
                if data["numero_conta"] == users["numero_conta"]:
                    conta_index = database_users.index(users)
                    break
            database_users[data["user_index"]]["saldo"] = str(
                decimal.Decimal(database_users[data["user_index"]]["saldo"])
                - decimal.Decimal(data["valor_transferencia"]))

            database_users[data["user_index"]]["transferencias"].append([data["numero_conta"],"-" + "R$ " + data["valor_transferencia"], str(datetime.datetime.now()),"Deposito em conta corrente",database_users[conta_index]["nome"]])
            database_users[conta_index]["transferencias"].append([database_users[data["user_index"]]["numero_conta"], "+" + "R$ " + data["valor_transferencia"], str(datetime.datetime.now()),"Deposito em conta corrente",database_users[data["user_index"]]["nome"]])

            database_users[conta_index]["saldo"] = str(
                decimal.Decimal(database_users[conta_index]["saldo"])
                + decimal.Decimal(data["valor_transferencia"])
            )
    with open(database_path, "w", encoding="utf-8") as dbw:
        json.dump(database_users, dbw, indent=4, ensure_ascii=False)
    if transferencia_invalida == False:
        conn.send("sucess".encode("utf-8"))
    else:
        conn.send("ERROR".encode("utf-8"))


while True:
    # Etapa 1: recebe a operação
    operation = conn.recv(1024).decode()
    print(f"Operação: {operation}")

    # Etapa 2: recebe os dados
    data = conn.recv(1024)
    payload = data.decode("utf-8")
    dados = json.loads(payload)
    print(f"Dados recebidos: {payload}")

    # processar oque fazer com base no 'operation'
    if operation == "REGISTER":
        server_register_user(dados)
    if operation == "LOGIN":
        print("Fazendo login:", payload)
        server_check_user_database(dados)
    if operation == "TRANSFER":
        print("fazendo transferencia")
        server_start_transference(dados)
    if operation == "INFO":
        server_search_client_info(dados)
