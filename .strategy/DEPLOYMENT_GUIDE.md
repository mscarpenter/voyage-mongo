# 🚀 Guia de Deploy - Publicando no GitHub

Este guia te ajuda a publicar o **Resilient RAG Arena** no GitHub de forma profissional.

---

## ✅ Checklist Pré-Deploy

### 1. Verificar Arquivos Sensíveis

- [ ] `.env` está no `.gitignore` ✅
- [ ] Não há API keys no código
- [ ] Não há credenciais hardcoded
- [ ] `results/` está no `.gitignore` ✅

### 2. Verificar Documentação

- [ ] README.md está completo ✅
- [ ] LICENSE existe ✅
- [ ] CONTRIBUTING.md existe ✅
- [ ] ROADMAP.md existe ✅
- [ ] .env.example existe ✅

### 3. Verificar Assets

- [ ] Gráficos copiados para `assets/` ✅
- [ ] Assets não estão no `.gitignore` ✅
- [ ] Imagens aparecem no README

---

## 📦 Passo 1: Preparar o Repositório Local

### 1.1 Verificar Status do Git

```bash
cd ~/voyage-mongo
git status
```

**Esperado**: Ver todos os arquivos novos listados.

### 1.2 Adicionar Todos os Arquivos

```bash
# Adicionar todos os arquivos
git add .

# Verificar o que será commitado
git status
```

### 1.3 Fazer o Commit Inicial

```bash
git commit -m "feat: initial commit - Resilient RAG Arena

- Implemented 3 RAG approaches (Baseline, Contextualized, Hybrid)
- Added resilience layers (Exponential Backoff, Smart Batching, Throttling)
- Integrated Voyage AI embeddings and MongoDB Atlas Vector Search
- Generated professional visualizations (Recall, MRR, NDCG charts)
- Complete documentation (README, CONTRIBUTING, ROADMAP)
- Added CI/CD with GitHub Actions
- MIT License"
```

---

## 🌐 Passo 2: Criar Repositório no GitHub

### 2.1 Via Interface Web (Recomendado)

1. Acesse: https://github.com/new
2. **Repository name**: `voyage-mongo` ou `resilient-rag-arena`
3. **Description**: `🛡️ Production-ready RAG benchmark with resilience layers for API rate limits. Compares 3 embedding approaches using Voyage AI + MongoDB Atlas.`
4. **Visibility**: Public
5. **NÃO** marque "Initialize with README" (já temos um)
6. **NÃO** adicione .gitignore ou license (já temos)
7. Clique em **Create repository**

### 2.2 Via GitHub CLI (Alternativo)

```bash
# Instalar gh CLI (se não tiver)
# Windows: winget install GitHub.cli
# Linux: sudo apt install gh

# Autenticar
gh auth login

# Criar repositório
gh repo create resilient-rag-arena --public --source=. --remote=origin --push
```

---

## 🔗 Passo 3: Conectar e Fazer Push

### 3.1 Adicionar Remote

```bash
# Substitua SEU_USUARIO pelo seu username do GitHub
git remote add origin https://github.com/SEU_USUARIO/resilient-rag-arena.git

# Verificar
git remote -v
```

### 3.2 Fazer o Push Inicial

```bash
# Push para a branch main
git push -u origin main
```

**Se der erro de branch**: Pode ser que o Git use `master` em vez de `main`:

```bash
# Renomear branch para main
git branch -M main

# Tentar push novamente
git push -u origin main
```

---

## 🎨 Passo 4: Configurar o Repositório no GitHub

### 4.1 Adicionar Topics

No GitHub, vá em **Settings** → **Topics** e adicione:

```
python
rag
vector-search
mongodb
voyage-ai
embeddings
machine-learning
nlp
benchmark
resilience
error-handling
production-ready
```

### 4.2 Adicionar Descrição e Website

- **Description**: `🛡️ Production-ready RAG benchmark with resilience layers for API rate limits`
- **Website**: Link do seu portfólio ou LinkedIn (opcional)

### 4.3 Configurar About

Marque:
- [x] Releases
- [x] Packages
- [x] Deployments

---

## 📋 Passo 5: Criar a Primeira Release

### 5.1 Via Interface Web

1. Vá em **Releases** → **Create a new release**
2. **Tag version**: `v1.0.0`
3. **Release title**: `🚀 v1.0.0 - Resilient RAG Arena`
4. **Description**:

```markdown
## 🎉 First Release - Resilient RAG Arena

Production-ready RAG benchmark system with built-in resilience for API rate limits.

### ✨ Features

- **3 RAG Approaches**: Baseline, Contextualized, and Hybrid
- **Resilience Layers**: 
  - 🔄 Exponential Backoff
  - 📦 Smart Batching
  - ⏱️ Controlled Throttling
- **Integrations**: Voyage AI + MongoDB Atlas Vector Search
- **Metrics**: Recall@k, MRR, NDCG@5
- **Visualizations**: Professional charts and heatmaps

### 📊 Benchmark Results

- ✅ 2+ hours of execution without failures
- ✅ 18MB of technical documentation processed
- ✅ Zero manual intervention required

### 🛠️ Tech Stack

- Python 3.8+
- Voyage AI (voyage-context-3)
- MongoDB Atlas
- PyMuPDF, Matplotlib, Seaborn

### 📖 Documentation

- [README](README.md) - Complete guide
- [CONTRIBUTING](CONTRIBUTING.md) - How to contribute
- [ROADMAP](ROADMAP.md) - Future plans

### 🙏 Acknowledgments

Special thanks to MongoDB and Voyage AI for their amazing tools!

---

**Full Changelog**: Initial release
```

5. Clique em **Publish release**

### 5.2 Via GitHub CLI

```bash
gh release create v1.0.0 \
  --title "🚀 v1.0.0 - Resilient RAG Arena" \
  --notes "First release with resilience layers for production-ready RAG benchmarking"
```

---

## 🎥 Passo 6: Criar Demonstração (Opcional mas Recomendado)

### 6.1 Gravar Vídeo do Terminal

**Ferramentas**:
- **Windows**: OBS Studio ou Windows Game Bar (Win + G)
- **Linux**: asciinema ou SimpleScreenRecorder
- **Mac**: QuickTime ou asciinema

**O que gravar** (2-3 minutos):

1. Mostrar estrutura do projeto (`tree` ou `ls -la`)
2. Rodar `python test_installation.py`
3. Rodar `python run_arena.py --approaches baseline --max-chunks 10`
4. Mostrar os logs de retry: `⏳ Rate limit hit. Waiting 60s...`
5. Mostrar gráficos gerados em `results/plots/`

### 6.2 Fazer Upload

- **YouTube**: Criar vídeo não-listado
- **GitHub**: Adicionar à release ou criar pasta `demos/`

---

## 📢 Passo 7: Divulgação

### 7.1 LinkedIn Post

Use o template em `LINKEDIN_POST_FINAL.md`:

1. Copie a versão compactada (PT ou EN)
2. Substitua `[SEU_LINK]` pelo link do GitHub
3. Anexe screenshot do terminal ou diagrama
4. Poste no horário de pico (Terça-Quinta, 8h-10h)

### 7.2 Twitter/X Thread

Exemplo de thread:

```
🧵 I built a RAG benchmark that runs for 2+ hours without failures on a FREE API tier.

Here's how I engineered resilience into the system:

1/7 🧵
```

```
⏳ Rate limit hit. Waiting 60s...

That terminal print was the moment I realized my code wasn't failing—it was working perfectly.

2/7
```

[Continue com os pontos principais...]

### 7.3 Reddit

**Subreddits**:
- r/Python - Foco em engenharia de software
- r/MachineLearning - Foco em RAG e embeddings
- r/learnprogramming - Foco em error handling

**Título sugerido**:
> "Built a production-ready RAG benchmark with resilience layers for API rate limits [Python]"

### 7.4 Dev.to / Medium

Escreva um artigo técnico aprofundado (1-2 semanas depois do post no LinkedIn).

**Título sugerido**:
> "Building Resilient RAG Systems: How I Handled API Rate Limits with Exponential Backoff and Smart Batching"

---

## 🔄 Passo 8: Manutenção Contínua

### 8.1 Responder Issues

- Configure notificações do GitHub
- Responda issues em até 48h
- Use labels: `bug`, `enhancement`, `question`, `help wanted`

### 8.2 Aceitar Pull Requests

- Revise código cuidadosamente
- Peça testes se necessário
- Agradeça contribuidores
- Adicione ao README na seção de agradecimentos

### 8.3 Releases Futuras

Quando adicionar features:

```bash
# Fazer mudanças
git add .
git commit -m "feat: add cache support for embeddings"
git push

# Criar nova release
gh release create v1.1.0 --title "v1.1.0 - Cache Support" --notes "Added SQLite cache for embeddings"
```

---

## 📊 Passo 9: Monitorar Métricas

### GitHub Insights

Acompanhe em **Insights** → **Traffic**:
- Views
- Unique visitors
- Clones
- Referrers

### Metas (30 dias):

- [ ] 50+ stars
- [ ] 10+ forks
- [ ] 5+ issues/PRs
- [ ] 500+ views

---

## 🎯 Checklist Final

### Antes de Divulgar

- [ ] Repositório público no GitHub
- [ ] README com badges e imagens
- [ ] LICENSE adicionada
- [ ] Release v1.0.0 criada
- [ ] Topics configurados
- [ ] Link do GitHub testado

### Divulgação

- [ ] Post no LinkedIn agendado
- [ ] Thread no Twitter preparada
- [ ] Posts no Reddit rascunhados
- [ ] Respostas para comentários preparadas

### Pós-Divulgação

- [ ] Monitorar comentários (primeiras 2h)
- [ ] Responder todas as perguntas
- [ ] Agradecer compartilhamentos
- [ ] Atualizar README se necessário

---

## 🆘 Troubleshooting

### "Permission denied (publickey)"

```bash
# Usar HTTPS em vez de SSH
git remote set-url origin https://github.com/SEU_USUARIO/resilient-rag-arena.git
```

### "Large files detected"

```bash
# Verificar tamanho dos arquivos
find . -type f -size +50M

# Se necessário, usar Git LFS
git lfs install
git lfs track "*.pdf"
```

### "Merge conflict"

```bash
# Pull primeiro
git pull origin main --rebase

# Resolver conflitos
# Depois:
git add .
git rebase --continue
git push
```

---

## 🎉 Pronto!

Seu projeto está no ar! 🚀

Agora é só acompanhar o crescimento e continuar melhorando.

**Próximos passos**: Veja o [ROADMAP.md](ROADMAP.md) para ideias de features futuras.

Boa sorte! 💪
