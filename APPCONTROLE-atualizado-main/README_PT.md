# Sistema de Controle Interno - Budget Master

## 📋 Descrição

Sistema profissional de controle interno para gestão de recursos e despesas empresariais, 100% em Português Brasileiro e funcionando completamente OFFLINE.

## ✨ Funcionalidades

### 1. Painel de Controle
- Gráficos semanais de despesas operacionais, despesas adicionais e uso de ferramentas
- Totais e médias automáticas
- Alertas visuais quando limites são excedidos

### 2. Despesas Operacionais
- Formulário para entrada de: data, descrição, categoria, valor e responsável
- Tabela com todas as entradas e opções de editar/excluir
- Filtros por semana e categoria
- Exportação para PDF e Excel

### 3. Ferramentas
- Cadastro de ferramentas com: nome, número de série, responsável, status e data de aquisição
- Status: Em Uso, Manutenção, Disponível
- Sistema de busca e filtro por status
- Exportação para PDF e Excel

### 4. Despesas Adicionais (Extras)
- Registro simples de despesas não planejadas
- Totais mensais automáticos
- Alertas quando limite definido é excedido

### 5. Configurações
- Definição de limites de despesas semanais e mensais
- Controle de permissões por função (Admin/Usuário)

### 6. Notificações
- Sistema de notificações in-app
- Alertas automáticos quando limites são excedidos

## 🚀 Como Usar

### Primeiro Acesso

1. **Registrar um Usuário Administrador**
   - Acesse o sistema
   - Clique em "Registrar"
   - Preencha nome de usuário e senha
   - Selecione "Administrador" como função
   - Clique em "Registrar"

2. **Fazer Login**
   - Use suas credenciais para entrar no sistema

### Navegação

- **Painel de Controle**: Visão geral das finanças e recursos
- **Despesas Operacionais**: Gerencie despesas do dia a dia
- **Ferramentas**: Controle o inventário de ferramentas
- **Despesas Adicionais**: Registre gastos extras não planejados
- **Configurações**: Defina limites e veja informações do usuário

### Permissões

**Administrador pode:**
- Criar, editar e excluir todas as despesas
- Criar, editar e excluir ferramentas
- Alterar configurações de limites
- Ver todas as notificações

**Usuário pode:**
- Criar despesas operacionais e adicionais
- Editar e excluir apenas suas próprias despesas
- Visualizar ferramentas (sem editar)
- Ver configurações (sem alterar)
- Ver notificações

## 💾 Funcionamento OFFLINE

Este sistema funciona 100% offline no seu computador. Todos os dados são armazenados localmente usando MongoDB.

### Requisitos do Sistema
- MongoDB rodando localmente (já configurado)
- Node.js e Yarn (já instalados)
- Python 3.11+ (já instalado)

### Como Iniciar o Sistema

```bash
# Iniciar todos os serviços
sudo supervisorctl restart all

# Verificar status
sudo supervisorctl status

# O sistema estará disponível em:
# Frontend: https://seu-dominio (ou localhost:3000 em desenvolvimento)
# Backend API: http://localhost:8001
```

### Verificar Logs

```bash
# Logs do backend
tail -f /var/log/supervisor/backend.err.log

# Logs do frontend
tail -f /var/log/supervisor/frontend.err.log
```

## 📊 Exportação de Relatórios

### PDF
- Relatórios formatados profissionalmente
- Inclui data de geração
- Totais calculados automaticamente

### Excel
- Planilhas com todos os dados
- Pronto para análise adicional
- Compatível com Excel, LibreOffice, Google Sheets

## 🎨 Design

- Tema escuro com destaques em azul e cinza
- Interface responsiva (funciona em desktop, tablet e mobile)
- Cabeçalho fixo com menu lateral
- Ícones e números em cartões visuais

## 🔒 Segurança

- Autenticação com JWT (JSON Web Tokens)
- Senhas criptografadas com bcrypt
- Controle de permissões por função
- Sessões com expiração de 7 dias

## 📱 Tecnologias

**Frontend:**
- React 19
- Tailwind CSS
- Recharts (gráficos)
- jsPDF (exportação PDF)
- XLSX (exportação Excel)
- Axios (requisições HTTP)

**Backend:**
- FastAPI (Python)
- MongoDB (banco de dados)
- PyJWT (autenticação)
- Bcrypt (criptografia)

## 🛠️ Manutenção

### Backup do Banco de Dados

```bash
# Fazer backup
mongodump --db test_database --out /backup/$(date +%Y%m%d)

# Restaurar backup
mongorestore --db test_database /backup/20250101/test_database
```

### Limpar Dados

```bash
# Conectar ao MongoDB
mongo

# Usar o banco de dados
use test_database

# Limpar coleção específica
db.operational_expenses.deleteMany({})
db.additional_expenses.deleteMany({})
db.tools.deleteMany({})
db.notifications.deleteMany({})

# ⚠️ CUIDADO: Não apague a coleção de usuários ou você perderá o acesso!
```

## 📞 Suporte

Para suporte ou dúvidas sobre o sistema, consulte a documentação técnica ou entre em contato com o administrador do sistema.

## 📝 Licença

Sistema desenvolvido para uso interno da empresa.

---

**Desenvolvido com ❤️ em 100% Português Brasileiro**
