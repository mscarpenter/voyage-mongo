# 🤝 Contribuindo para o RAG Arena

Obrigado por considerar contribuir para o RAG Arena! Este documento fornece diretrizes para contribuições.

## 🎯 Como Contribuir

### 1. Reportar Bugs

Se você encontrou um bug, por favor abra uma **Issue** com:
- Descrição clara do problema
- Passos para reproduzir
- Comportamento esperado vs atual
- Ambiente (OS, Python version, etc.)
- Logs relevantes

### 2. Sugerir Melhorias

Abra uma **Issue** com a tag `enhancement` descrevendo:
- O problema que a melhoria resolve
- Sua solução proposta
- Alternativas consideradas
- Impacto esperado

### 3. Contribuir com Código

#### Workflow

1. **Fork** o repositório
2. **Clone** seu fork:
   ```bash
   git clone https://github.com/seu-usuario/voyage-mongo.git
   cd voyage-mongo
   ```

3. **Crie uma branch** para sua feature:
   ```bash
   git checkout -b feature/minha-feature
   ```

4. **Faça suas alterações** seguindo as diretrizes abaixo

5. **Commit** suas mudanças:
   ```bash
   git commit -am 'feat: adiciona nova feature X'
   ```

6. **Push** para sua branch:
   ```bash
   git push origin feature/minha-feature
   ```

7. **Abra um Pull Request** descrevendo suas mudanças

#### Diretrizes de Código

- **Python Style**: Siga PEP 8
- **Docstrings**: Use Google-style docstrings
- **Type Hints**: Adicione type hints quando possível
- **Testes**: Adicione testes para novas features
- **Commits**: Use [Conventional Commits](https://www.conventionalcommits.org/)

#### Conventional Commits

```
feat: adiciona nova feature
fix: corrige bug X
docs: atualiza documentação
refactor: refatora código Y
test: adiciona testes para Z
chore: atualiza dependências
```

### 4. Áreas que Precisam de Contribuição

#### 🔥 Alta Prioridade

- [ ] **Cache de Embeddings**: Implementar cache local (SQLite/JSON) para evitar chamadas duplicadas
- [ ] **Interface CLI**: Melhorar argparse com mais opções configuráveis
- [ ] **Docker Support**: Criar Dockerfile para facilitar execução
- [ ] **Testes Unitários**: Aumentar cobertura de testes
- [ ] **Documentação**: Adicionar mais exemplos e tutoriais

#### 💡 Ideias para Contribuição

- [ ] Suporte para outros modelos de embedding (OpenAI, Cohere)
- [ ] Integração com outros vector stores (Pinecone, Weaviate)
- [ ] Dashboard web para visualizar resultados
- [ ] Suporte para outros formatos de documentos (DOCX, HTML)
- [ ] Benchmark com datasets públicos (BEIR, MS MARCO)
- [ ] Otimização de performance (paralelização, async)

## 🧪 Testando Suas Mudanças

### Executar Testes

```bash
# Instalar dependências de teste
pip install -r requirements-dev.txt

# Executar testes
pytest tests/

# Com cobertura
pytest --cov=src tests/
```

### Testar Manualmente

```bash
# Testar instalação
python test_installation.py

# Testar pipeline completo
python run_arena.py --approaches baseline --max-chunks 10
```

## 📝 Processo de Review

1. **Automated Checks**: CI/CD rodará testes automaticamente
2. **Code Review**: Mantenedores revisarão seu código
3. **Feedback**: Você pode precisar fazer ajustes
4. **Merge**: Após aprovação, seu PR será merged!

## 🎨 Estilo de Código

### Exemplo de Função Bem Documentada

```python
def embed_with_resilience(
    chunks: List[str],
    max_retries: int = 5,
    initial_batch_size: int = 128
) -> List[List[float]]:
    """
    Embeds chunks with exponential backoff and smart batching.
    
    Args:
        chunks: List of text chunks to embed
        max_retries: Maximum number of retry attempts
        initial_batch_size: Initial batch size (will be reduced on TPM errors)
    
    Returns:
        List of embedding vectors
    
    Raises:
        RateLimitError: If max retries exceeded
    
    Example:
        >>> chunks = ["chunk 1", "chunk 2"]
        >>> embeddings = embed_with_resilience(chunks, max_retries=3)
    """
    # Implementation...
```

## 🐛 Reportando Vulnerabilidades de Segurança

Se você encontrou uma vulnerabilidade de segurança, **NÃO** abra uma issue pública.

Em vez disso, envie um email para: [seu-email@example.com]

## 📜 Código de Conduta

### Nossos Padrões

- ✅ Seja respeitoso e inclusivo
- ✅ Aceite críticas construtivas
- ✅ Foque no que é melhor para a comunidade
- ❌ Não use linguagem ofensiva
- ❌ Não faça ataques pessoais
- ❌ Não publique informações privadas de outros

### Aplicação

Violações do código de conduta podem resultar em:
1. Aviso
2. Ban temporário
3. Ban permanente

## 🙏 Reconhecimento

Todos os contribuidores serão adicionados ao README na seção de agradecimentos!

---

**Obrigado por contribuir! 🚀**

Se tiver dúvidas, abra uma issue ou entre em contato.
