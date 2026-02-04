# Tutorial Didático: Orquestração de Agentes com LangGraph

Este tutorial progressivo ensina orquestração de agentes de IA usando LangGraph, desde conceitos básicos até padrões avançados de coordenação multi-agente.

## 📚 Estrutura do Tutorial

### Arquivo 0: `00_pydantic_vantagens.py` ⭐ NOVO

**Por que usar Pydantic?**

- Comparação TypedDict vs Pydantic
- Validação automática de tipos
- Valores padrão e factories
- Validadores customizados
- Serialização/deserialização
- Compatibilidade com LangGraph + reducers

### Arquivo 1: `01_fundamentos_grafo.py`

**Conceitos básicos do LangGraph**

- O que é um StateGraph e por que usar grafos
- Nós (nodes) e arestas (edges)
- MessagesState vs Estado customizado com **Pydantic**
- Fluxo START → nós → END
- Compilação e invocação

### Arquivo 2: `02_agente_com_ferramentas.py`

**Agente com ferramentas (tools)**

- Integração com OpenAI GPT-4o
- Definição de ferramentas com `@tool`
- ToolNode para execução de ferramentas
- Roteamento condicional (should_continue)
- Loop de raciocínio do agente (ReAct pattern)
- **Design Pattern**: Registry Pattern

### Arquivo 3: `03_gerenciamento_estado.py`

**Gerenciamento avançado de estado**

- **Pydantic BaseModel** para estado customizado com validação
- Reducers e Annotated para acumulação de dados
- Checkpointing com MemorySaver
- Recuperação de estado entre execuções
- Thread IDs para múltiplas conversas
- **Design Pattern**: State Pattern

### Arquivo 4: `04_multiplos_agentes.py`

**Múltiplos agentes especializados**

- ResearcherAgent: especializado em pesquisa e análise
- CoderAgent: especializado em código e programação
- Separação de responsabilidades entre agentes
- Ferramentas específicas por agente
- System prompts especializados
- **Design Pattern**: Factory Pattern

### Arquivo 5: `05_orquestracao_completa.py`

**Orquestração completa com Supervisor**

Demonstra os 3 tipos de orquestração:

1. **Sequencial**: Agentes executam em ordem fixa
   - Researcher → Coder → Resposta final
   - Útil quando há dependência entre tarefas

2. **Paralela**: Agentes executam simultaneamente
   - Usa execução concorrente
   - Agregação de resultados
   - Útil para tarefas independentes

3. **Hierárquica**: Supervisor decide dinamicamente
   - Supervisor analisa e escolhe qual agente chamar
   - Loop até a tarefa ser concluída
   - Útil para roteamento inteligente

**Design Patterns**: Strategy Pattern + Factory Pattern

---

## 🎯 Início Rápido

Execute o menu interativo:

```bash
python main.py
```

Você verá:

```
======================================================================
               TUTORIAL LANGGRAPH - MENU PRINCIPAL
======================================================================

  [00] Por que usar Pydantic?
       └─ Comparação TypedDict vs Pydantic e vantagens

  [01] Fundamentos do LangGraph
       └─ Conceitos básicos: StateGraph, nós, arestas

  [02] Agente com Ferramentas
       └─ Tools, ToolNode, roteamento condicional

  [03] Gerenciamento de Estado
       └─ Pydantic, reducers, checkpointing

  [04] Múltiplos Agentes
       └─ Researcher e Coder com Factory Pattern

  [05] Orquestração Completa
       └─ 3 padrões: Sequencial, Paralelo, Hierárquico

  [99] Executar TODOS em sequência
   [0] Sair

======================================================================
Digite sua escolha:
```

---

## 🚀 Instalação e Configuração

### 1. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 2. Configurar API Key da OpenAI

Crie um arquivo `.env` na raiz do projeto:

```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione sua chave da OpenAI:

```
OPENAI_API_KEY=sk-sua-chave-aqui
```

> **Obtenha sua chave em**: https://platform.openai.com/api-keys

---

## 📖 Como Usar

### Opção 1: Menu Interativo (Recomendado) ⭐

Execute o menu principal e escolha qual tutorial rodar:

```bash
python main.py
```

O menu permite:

- **[00-05]** - Executar um tutorial específico
- **[99]** - Executar TODOS em sequência
- **[0]** - Sair

### Opção 2: Executar Diretamente

Execute os arquivos em ordem para aprendizado progressivo:

```bash
python 00_pydantic_vantagens.py  # Entenda por que usar Pydantic
python 01_fundamentos_grafo.py
python 02_agente_com_ferramentas.py
python 03_gerenciamento_estado.py
python 04_multiplos_agentes.py
python 05_orquestracao_completa.py
```

### Opção 3: Executar Arquivo Específico

Cada arquivo é independente e pode ser executado sozinho:

```bash
python 03_gerenciamento_estado.py
```

---

## 🎯 Padrões de Orquestração

| Padrão          | Características                                                                     | Quando Usar                                                                       |
| --------------- | ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------- |
| **Sequencial**  | • Ordem fixa<br>• Saída de um → entrada do outro<br>• Execução serial               | • Tarefas dependentes<br>• Pipeline de dados<br>• Ordem importa                   |
| **Paralela**    | • Execução simultânea<br>• Independência entre agentes<br>• Agregação de resultados | • Tarefas independentes<br>• Otimizar tempo<br>• Múltiplas perspectivas           |
| **Hierárquica** | • Roteamento dinâmico<br>• Supervisor coordena<br>• Loop até completar              | • Decisão baseada em contexto<br>• Complexidade variável<br>• Chamadas iterativas |

---

## 🏗️ Design Patterns Utilizados

### Registry Pattern (Arquivo 2)

Gerencia ferramentas de forma centralizada, facilitando adicionar/remover capabilities dos agentes.

### State Pattern (Arquivo 3)

Controle explícito de transições de estado, essencial para fluxos complexos e máquinas de estado.

### Factory Pattern (Arquivos 4 e 5)

Criação padronizada de agentes, facilitando manutenção e extensão.

### Strategy Pattern (Arquivo 5)

Permite trocar algoritmos de orquestração dinamicamente sem alterar código cliente.

---

## 📊 Estrutura de Arquivos

```
aula3/
├── requirements.txt              # Dependências (inclui Pydantic)
├── .env.example                  # Exemplo de configuração
├── .gitignore                    # Arquivos ignorados pelo git
├── README.md                     # Este arquivo
├── main.py                       # 🎯 Menu interativo principal
├── 00_pydantic_vantagens.py     # ⭐ Por que usar Pydantic
├── 01_fundamentos_grafo.py      # Conceitos básicos com Pydantic
├── 02_agente_com_ferramentas.py # Agente com tools
├── 03_gerenciamento_estado.py   # Estado Pydantic e checkpointing
├── 04_multiplos_agentes.py      # Agentes especializados
└── 05_orquestracao_completa.py  # 3 padrões de orquestração
```

---

## 🎓 Conceitos Aprendidos

✅ Grafos de estado com LangGraph  
✅ **Pydantic BaseModel** para estados com validação robusta  
✅ Integração com LLMs (OpenAI GPT-4o)  
✅ Criação e gerenciamento de ferramentas  
✅ Estado customizado e persistência  
✅ Múltiplos agentes especializados  
✅ 3 padrões de orquestração  
✅ Design patterns aplicados (Registry, State, Factory, Strategy)  
✅ Loops de raciocínio (ReAct pattern)  
✅ Roteamento condicional  
✅ Checkpointing e recuperação de estado  
✅ Validação de tipos em runtime com Pydantic

---

## 🔧 Requisitos

- Python 3.10+
- Conta OpenAI com API key
- Dependências listadas em `requirements.txt`:
  - langgraph >= 0.2.0
  - langchain >= 0.3.0
  - langchain-openai >= 0.2.0
  - python-dotenv >= 1.0.0
  - **pydantic >= 2.0.0** (para validação de estados)

---

## 💡 Próximos Passos

Após completar o tutorial, você pode:

1. **Criar novos agentes especializados**
   - Adicione domínios como finanças, saúde, marketing
   - Defina ferramentas específicas para cada domínio

2. **Combinar padrões de orquestração**
   - Use sequencial + paralelo
   - Crie hierarquias multi-nível

3. **Adicionar persistência**
   - Implemente checkpointing na orquestração
   - Use databases para armazenar estados

4. **Otimizar performance**
   - Cache de resultados
   - Rate limiting
   - Retry logic

5. **Produtizar**
   - Adicionar logs estruturados
   - Métricas e observabilidade
   - Error handling robusto
   - Testes unitários

---

## 📝 Notas

- Os exemplos são didáticos e simplificados
- Em produção, adicione tratamento de erros mais robusto
- Considere custos de chamadas à API
- Use temperature adequada para cada caso de uso
- Implemente rate limiting se necessário

---

## 🤝 Contribuindo

Este é um material didático. Sugestões de melhorias são bem-vindas!

---

## 📄 Licença

Material educacional para fins didáticos.

---

**Desenvolvido com 💙 para ensinar orquestração de agentes com LangGraph**
