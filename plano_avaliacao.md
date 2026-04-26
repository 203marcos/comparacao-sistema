# Projeto de Avaliacao de Desempenho com Observabilidade

## 1. Sistemas comparados

- Sistema A: Windows (host)
- Sistema B: WSL2 (Ubuntu no mesmo host)

## 2. Criterios e metricas

- Tempo de resposta (latencia): media, p50, p95, maximo
- Throughput: requisicoes por segundo (req/s)
- Taxa de sucesso: percentual de respostas validas
- Uso de recursos: CPU e memoria durante o teste
- Qualidade da observabilidade: capacidade de correlacionar fluxo pelo request_id

## 3. Carga de trabalho (workload)

- Endpoint testado: /pedido
- Fluxo interno: pedido -> pagamento -> notificacao
- Cada requisicao passa por middleware com request_id unico
- Rodadas sugeridas por sistema: 3 rodadas de 30 requisicoes

## 4. Procedimento experimental

1. Subir API no ambiente alvo (Windows ou WSL2)
2. Executar benchmark e salvar CSV da rodada
3. Registrar uso de CPU/memoria durante a execucao
4. Repetir 3 vezes para cada sistema
5. Comparar os CSVs com o script de comparacao

## 5. Comandos de coleta

### 5.1 Rodar API

```bash
python -m uvicorn main:app --reload
```

### 5.2 Benchmark no Windows (PowerShell)

```powershell
.\venv\Scripts\python.exe benchmark.py --system windows --requests 30 --output results/windows_run1.csv
.\venv\Scripts\python.exe benchmark.py --system windows --requests 30 --output results/windows_run2.csv
.\venv\Scripts\python.exe benchmark.py --system windows --requests 30 --output results/windows_run3.csv
```

### 5.3 Benchmark no WSL2

```bash
python benchmark.py --system wsl2 --requests 30 --output results/wsl2_run1.csv
python benchmark.py --system wsl2 --requests 30 --output results/wsl2_run2.csv
python benchmark.py --system wsl2 --requests 30 --output results/wsl2_run3.csv
```

### 5.4 Comparacao rapida (exemplo de uma rodada)

```bash
python compare_results.py --a results/windows_run1.csv --a-label windows --b results/wsl2_run1.csv --b-label wsl2
```

## 6. Proposta de apresentacao dos resultados

- Tabela comparativa por metrica (media e p95)
- Grafico de barras para latencia media e p95
- Grafico de linhas para variacao entre rodadas
- Evidencias de logs com mesmo request_id ao longo do fluxo

## 7. Estrutura sugerida para conclusao

- Qual sistema teve menor latencia media e p95
- Qual sistema teve maior estabilidade (menor variacao)
- Impacto observado em CPU/memoria
- Discussao sobre facilidade de debug e observabilidade
- Limites do experimento e melhorias futuras
