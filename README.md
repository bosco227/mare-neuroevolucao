# Maré 🐟

**[Abrir a demonstração no navegador](https://mare-neuroevolucao.vercel.app/)**

A versão web usa o mesmo motor Python do aplicativo desktop. O Pyodide carrega pela internet e roda em um Web Worker. Cada visitante tem sua própria simulação, que pausa quando a aba fica oculta. Use os botões na tela e exporte o CSV antes de recarregar a página. Os atalhos de teclado abaixo são da versão desktop.

**Como um cardume muda quando cada geração herda as decisões dos peixes mais bem-sucedidos?** Maré é um simulador interativo de neuroevolução em Python e Pygame CE. O usuário controla o ambiente e observa como a seleção altera as estratégias de navegação.

![Simulação na geração 13 com o histórico de pontuação](preview.png)

## Executar no computador

Use Python 3.11 ou superior com suporte ao pygame-ce. Ambiente testado em Windows com Python 3.14.5. Na pasta do projeto, execute no PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Com o ambiente instalado, também é possível abrir **Iniciar.bat**. Em Linux e macOS, substitua o caminho do executável do ambiente por `.venv/bin/python`.

## Experimento sugerido

1. Pressione **V** três vezes para chegar a 8×. Observe os peixes nas primeiras gerações.
2. Deixe a simulação chegar à geração 31 e exporte os dados com **E**.
3. Aumente a quantidade de predadores para seis. Acompanhe a sobrevivência e a pontuação média nas próximas gerações.

| Controle | Ação |
| --- | --- |
| Espaço | Pausar ou continuar |
| V | Alternar entre 1×, 2×, 4× e 8× |
| ↑ e ↓ | Ajustar de zero a seis predadores |
| Clique na água | Adicionar um nutriente à geração atual, até 150 |
| E | Sobrescrever `historico.csv` com as gerações concluídas |
| R | Reiniciar com a mesma semente, dois predadores e histórico vazio |
| Esc | Sair |

O gráfico mostra até 50 gerações concluídas. Os valores abaixo das linhas correspondem à última delas. O CSV inclui número da geração, pontuações média e máxima, sobreviventes e quantidade de predadores no início e no fim.

## Como funciona

- **Percepção** — cada peixe recebe seis entradas. Para o alimento e o predador mais próximos, calcula a direção à frente, a direção lateral e a proximidade.
- **Decisão** — uma rede 6 → 5 → 1 com ativação tanh e 41 parâmetros controla o giro. A velocidade é constante. Predadores perseguem o peixe vivo mais próximo por uma regra fixa.
- **Avaliação** — cada alimento vale um ponto. A sobrevivência rende até três pontos proporcionais ao tempo em vida. A geração termina após 450 passos ou quando todos os peixes morrem.
- **Seleção** — dois dos 40 genomas passam intactos. Cada um dos outros 38 combina parâmetros de dois pais sorteados entre os dez melhores. Cada parâmetro tem 12% de chance de receber uma perturbação gaussiana com desvio padrão 0,28.

Os pesos permanecem fixos durante a vida do peixe. A aprendizagem acontece na população, entre gerações. A pontuação privilegia coleta de alimento e pode subir mesmo com queda na sobrevivência.

## Resultado de referência

Com a semente padrão 42, dois predadores e sem intervenção, a média passou de **3,94** na geração 1 para **13,34** na geração 30. Sobreviveram 24 e 17 peixes, respectivamente. É uma execução ilustrativa. Para comparar estratégias, repita com várias sementes e mantenha o ambiente igual entre os grupos.

Para reproduzir sem janela, execute este trecho em Python na raiz do projeto

```python
from ocean import Ocean

model = Ocean(seed=42)
while len(model.history) < 30:
    model.step()
for generation, average, best, alive, *_ in model.history:
    print(generation, round(average, 2), best, alive)
```

## Desenvolvimento

`ocean.py` contém o modelo e usa apenas a biblioteca padrão. `main.py` cuida da interface, controles e exportação. `test_ocean.py` cobre a simulação e os controles com vídeo virtual.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe main.py --seed 123
```

A janela usa 1200 × 740 pixels. A simulação atravessa bordas, mas os sensores medem distâncias diretas na tela. A taxa de reprodução depende do desempenho do computador.


