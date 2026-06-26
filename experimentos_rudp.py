import subprocess
import time

CENARIOS   = ["A", "B", "C"]
ARQUIVOS   = ["arquivo_100k.bin", "arquivo_500k.bin", "arquivo_1m.bin"]
LABELS     = ["100k", "500k", "1m"]
REPETICOES = 10

for cenario in CENARIOS:
    print(f"\n=== Aplicando cenário {cenario} ===")
    subprocess.run(["docker", "exec", "servidor", "bash", "/app/docker/setup_erro.sh", cenario])

    for i, arq in enumerate(ARQUIVOS):
        label = LABELS[i]
        print(f"\n--- R-UDP | {cenario} | {arq} ---")
        for rep in range(1, REPETICOES + 1):
            print(f"Execução {rep}/{REPETICOES}")
            subprocess.run([
                "docker", "exec", "cliente",
                "python3", "/app/web/web_cliente_rudp.py",
                arq, cenario, label
            ])
            time.sleep(0.5)

print("\nExperimentos R-UDP concluídos!")