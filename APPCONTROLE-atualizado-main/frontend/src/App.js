import React, { useState, useEffect, createContext, useContext } from 'react';
import '@/App.css';
import axios from 'axios';
import { jsPDF } from 'jspdf';
import 'jspdf-autotable';
import * as XLSX from 'xlsx';
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer } from 'recharts';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

// Auth Context
const AuthContext = createContext();

const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));

  useEffect(() => {
    if (token) {
      axios.defaults.headers.common['Authorization'] = `Bearer ${token}`;
      fetchUser();
    }
  }, [token]);

  const fetchUser = async () => {
    try {
      const response = await axios.get(`${API}/auth/me`);
      setUser(response.data);
    } catch (error) {
      console.error('Falha ao buscar usuário:', error);
      logout();
    }
  };

  const login = async (username, password) => {
    try {
      const response = await axios.post(`${API}/auth/login`, { username, password });
      setToken(response.data.token);
      setUser(response.data.user);
      localStorage.setItem('token', response.data.token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.token}`;
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Falha no login' };
    }
  };

  const register = async (username, password, role) => {
    try {
      const response = await axios.post(`${API}/auth/register`, { username, password, role });
      setToken(response.data.token);
      setUser(response.data.user);
      localStorage.setItem('token', response.data.token);
      axios.defaults.headers.common['Authorization'] = `Bearer ${response.data.token}`;
      return { success: true };
    } catch (error) {
      return { success: false, error: error.response?.data?.detail || 'Falha no registro' };
    }
  };

  const logout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('token');
    delete axios.defaults.headers.common['Authorization'];
  };

  return (
    <AuthContext.Provider value={{ user, login, register, logout, isAuthenticated: !!user }}>
      {children}
    </AuthContext.Provider>
  );
};

const useAuth = () => useContext(AuthContext);

// Componente de Tradução para Categorias
const translateCategory = (category) => {
  const translations = {
    'suprimentos': 'Suprimentos',
    'equipamentos': 'Equipamentos',
    'utilidades': 'Utilidades',
    'manutencao': 'Manutenção',
    'mao_de_obra': 'Mão de Obra',
    'outros': 'Outros'
  };
  return translations[category] || category;
};

const translateStatus = (status) => {
  const translations = {
    'em_uso': 'Em Uso',
    'manutencao': 'Manutenção',
    'disponivel': 'Disponível'
  };
  return translations[status] || status;
};

// Login/Register Component
const AuthPage = () => {
  const [isLogin, setIsLogin] = useState(true);
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('user');
  const [error, setError] = useState('');
  const { login, register } = useAuth();

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError('');

    const result = isLogin
      ? await login(username, password)
      : await register(username, password, role);

    if (!result.success) {
      setError(result.error);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 via-blue-900 to-gray-900 flex items-center justify-center px-4">
      <div className="max-w-md w-full bg-gray-800 rounded-lg shadow-2xl p-8">
        <h2 className="text-3xl font-bold text-center text-blue-400 mb-6">
          {isLogin ? 'Entrar' : 'Registrar'}
        </h2>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-gray-300 mb-2">Nome de Usuário</label>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            />
          </div>

          <div>
            <label className="block text-gray-300 mb-2">Senha</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full px-4 py-2 bg-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              required
            />
          </div>

          {!isLogin && (
            <div>
              <label className="block text-gray-300 mb-2">Função</label>
              <select
                value={role}
                onChange={(e) => setRole(e.target.value)}
                className="w-full px-4 py-2 bg-gray-700 text-white rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                <option value="user">Usuário</option>
                <option value="admin">Administrador</option>
              </select>
            </div>
          )}

          {error && (
            <div className="text-red-400 text-sm bg-red-900/30 p-3 rounded">{error}</div>
          )}

          <button
            type="submit"
            className="w-full bg-blue-600 hover:bg-blue-700 text-white font-bold py-3 rounded-lg transition duration-200"
          >
            {isLogin ? 'Entrar' : 'Registrar'}
          </button>
        </form>

        <p className="text-center text-gray-400 mt-4">
          {isLogin ? 'Não tem uma conta?' : 'Já tem uma conta?'}{' '}
          <button
            onClick={() => setIsLogin(!isLogin)}
            className="text-blue-400 hover:text-blue-300"
          >
            {isLogin ? 'Registrar' : 'Entrar'}
          </button>
        </p>
      </div>
    </div>
  );
};

// Notification Bell Component
const NotificationBell = () => {
  const [notifications, setNotifications] = useState([]);
  const [showDropdown, setShowDropdown] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  useEffect(() => {
    fetchNotifications();
    const interval = setInterval(fetchNotifications, 30000);
    return () => clearInterval(interval);
  }, []);

  const fetchNotifications = async () => {
    try {
      const response = await axios.get(`${API}/notifications`);
      setNotifications(response.data);
      setUnreadCount(response.data.filter(n => !n.read).length);
    } catch (error) {
      console.error('Falha ao buscar notificações:', error);
    }
  };

  const markAsRead = async (id) => {
    try {
      await axios.put(`${API}/notifications/${id}/read`);
      fetchNotifications();
    } catch (error) {
      console.error('Falha ao marcar notificação como lida:', error);
    }
  };

  const deleteNotification = async (id) => {
    try {
      await axios.delete(`${API}/notifications/${id}`);
      fetchNotifications();
    } catch (error) {
      console.error('Falha ao excluir notificação:', error);
    }
  };

  return (
    <div className="relative">
      <button
        onClick={() => setShowDropdown(!showDropdown)}
        className="relative p-2 text-gray-300 hover:text-white transition"
      >
        <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6.002 6.002 0 00-4-5.659V5a2 2 0 10-4 0v.341C7.67 6.165 6 8.388 6 11v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
        </svg>
        {unreadCount > 0 && (
          <span className="absolute top-0 right-0 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
            {unreadCount}
          </span>
        )}
      </button>

      {showDropdown && (
        <div className="absolute right-0 mt-2 w-80 bg-gray-800 rounded-lg shadow-xl z-50 max-h-96 overflow-y-auto">
          <div className="p-4 border-b border-gray-700">
            <h3 className="font-bold text-white">Notificações</h3>
          </div>
          {notifications.length === 0 ? (
            <p className="p-4 text-gray-400 text-center">Sem notificações</p>
          ) : (
            notifications.map((notif) => (
              <div
                key={notif.id}
                className={`p-4 border-b border-gray-700 ${!notif.read ? 'bg-blue-900/20' : ''}`}
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <p className="text-sm text-gray-300">{notif.message}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {new Date(notif.created_at).toLocaleString('pt-BR')}
                    </p>
                  </div>
                  <div className="flex gap-2 ml-2">
                    {!notif.read && (
                      <button
                        onClick={() => markAsRead(notif.id)}
                        className="text-blue-400 hover:text-blue-300 text-xs"
                        title="Marcar como lida"
                      >
                        ✓
                      </button>
                    )}
                    <button
                      onClick={() => deleteNotification(notif.id)}
                      className="text-red-400 hover:text-red-300 text-xs"
                      title="Excluir"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              </div>
            ))
          )}
        </div>
      )}
    </div>
  );
};

// Dashboard Component
const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      const response = await axios.get(`${API}/dashboard/stats`);
      setStats(response.data);
    } catch (error) {
      console.error('Falha ao buscar estatísticas:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-white text-center py-8">Carregando...</div>;
  }

  const categoryData = Object.entries(stats?.category_breakdown || {}).map(([name, value]) => ({
    name: translateCategory(name),
    value
  }));

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6', '#EC4899'];

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-white mb-6">Painel de Controle</h1>

      {/* Stats Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-gradient-to-br from-blue-600 to-blue-800 rounded-lg p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-blue-200 text-sm">Operacional Semanal</p>
              <p className="text-3xl font-bold text-white">R$ {stats?.weekly_operational_total?.toFixed(2)}</p>
              <p className="text-blue-200 text-xs mt-1">Média: R$ {stats?.weekly_operational_average?.toFixed(2)}/dia</p>
            </div>
            <svg className="w-12 h-12 text-blue-200" fill="currentColor" viewBox="0 0 20 20">
              <path d="M8.433 7.418c.155-.103.346-.196.567-.267v1.698a2.305 2.305 0 01-.567-.267C8.07 8.34 8 8.114 8 8c0-.114.07-.34.433-.582zM11 12.849v-1.698c.22.071.412.164.567.267.364.243.433.468.433.582 0 .114-.07.34-.433.582a2.305 2.305 0 01-.567.267z" />
              <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm1-13a1 1 0 10-2 0v.092a4.535 4.535 0 00-1.676.662C6.602 6.234 6 7.009 6 8c0 .99.602 1.765 1.324 2.246.48.32 1.054.545 1.676.662v1.941c-.391-.127-.68-.317-.843-.504a1 1 0 10-1.51 1.31c.562.649 1.413 1.076 2.353 1.253V15a1 1 0 102 0v-.092a4.535 4.535 0 001.676-.662C13.398 13.766 14 12.991 14 12c0-.99-.602-1.765-1.324-2.246A4.535 4.535 0 0011 9.092V7.151c.391.127.68.317.843.504a1 1 0 101.511-1.31c-.563-.649-1.413-1.076-2.354-1.253V5z" clipRule="evenodd" />
            </svg>
          </div>
          {stats?.weekly_limit_exceeded && (
            <div className="mt-2 text-yellow-300 text-xs">⚠️ Limite excedido!</div>
          )}
        </div>

        <div className="bg-gradient-to-br from-green-600 to-green-800 rounded-lg p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-green-200 text-sm">Adicional Mensal</p>
              <p className="text-3xl font-bold text-white">R$ {stats?.monthly_additional_total?.toFixed(2)}</p>
              <p className="text-green-200 text-xs mt-1">Limite: R$ {stats?.monthly_additional_expense_limit?.toFixed(2)}</p>
            </div>
            <svg className="w-12 h-12 text-green-200" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M4 4a2 2 0 00-2 2v4a2 2 0 002 2V6h10a2 2 0 00-2-2H4zm2 6a2 2 0 012-2h8a2 2 0 012 2v4a2 2 0 01-2 2H8a2 2 0 01-2-2v-4zm6 4a2 2 0 100-4 2 2 0 000 4z" clipRule="evenodd" />
            </svg>
          </div>
          {stats?.monthly_limit_exceeded && (
            <div className="mt-2 text-yellow-300 text-xs">⚠️ Limite excedido!</div>
          )}
        </div>

        <div className="bg-gradient-to-br from-purple-600 to-purple-800 rounded-lg p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-purple-200 text-sm">Total de Ferramentas</p>
              <p className="text-3xl font-bold text-white">{stats?.total_tools}</p>
              <p className="text-purple-200 text-xs mt-1">Em uso: {stats?.tools_in_use}</p>
            </div>
            <svg className="w-12 h-12 text-purple-200" fill="currentColor" viewBox="0 0 20 20">
              <path fillRule="evenodd" d="M11.49 3.17c-.38-1.56-2.6-1.56-2.98 0a1.532 1.532 0 01-2.286.948c-1.372-.836-2.942.734-2.106 2.106.54.886.061 2.042-.947 2.287-1.561.379-1.561 2.6 0 2.978a1.532 1.532 0 01.947 2.287c-.836 1.372.734 2.942 2.106 2.106a1.532 1.532 0 012.287.947c.379 1.561 2.6 1.561 2.978 0a1.533 1.533 0 012.287-.947c1.372.836 2.942-.734 2.106-2.106a1.533 1.533 0 01.947-2.287c1.561-.379 1.561-2.6 0-2.978a1.532 1.532 0 01-.947-2.287c.836-1.372-.734-2.942-2.106-2.106a1.532 1.532 0 01-2.287-.947zM10 13a3 3 0 100-6 3 3 0 000 6z" clipRule="evenodd" />
            </svg>
          </div>
        </div>

        <div className="bg-gradient-to-br from-orange-600 to-orange-800 rounded-lg p-6 shadow-lg">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-orange-200 text-sm">Status das Ferramentas</p>
              <div className="mt-2 space-y-1">
                <p className="text-sm text-white">Disponíveis: {stats?.tools_available}</p>
                <p className="text-sm text-white">Manutenção: {stats?.tools_maintenance}</p>
              </div>
            </div>
            <svg className="w-12 h-12 text-orange-200" fill="currentColor" viewBox="0 0 20 20">
              <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
              <path fillRule="evenodd" d="M4 5a2 2 0 012-2 3 3 0 003 3h2a3 3 0 003-3 2 2 0 012 2v11a2 2 0 01-2 2H6a2 2 0 01-2-2V5zm9.707 5.707a1 1 0 00-1.414-1.414L9 12.586l-1.293-1.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clipRule="evenodd" />
            </svg>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
          <h3 className="text-xl font-bold text-white mb-4">Despesas por Categoria</h3>
          {categoryData.length > 0 ? (
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie
                  data={categoryData}
                  cx="50%"
                  cy="50%"
                  labelLine={false}
                  label={(entry) => `${entry.name}: R$ ${entry.value.toFixed(0)}`}
                  outerRadius={80}
                  fill="#8884d8"
                  dataKey="value"
                >
                  {categoryData.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip formatter={(value) => `R$ ${value.toFixed(2)}`} />
              </PieChart>
            </ResponsiveContainer>
          ) : (
            <p className="text-gray-400 text-center py-8">Sem dados disponíveis</p>
          )}
        </div>

        <div className="bg-gray-800 rounded-lg p-6 shadow-lg">
          <h3 className="text-xl font-bold text-white mb-4">Distribuição de Status das Ferramentas</h3>
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={[
              { name: 'Em Uso', value: stats?.tools_in_use || 0 },
              { name: 'Manutenção', value: stats?.tools_maintenance || 0 },
              { name: 'Disponível', value: stats?.tools_available || 0 }
            ]}>
              <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
              <XAxis dataKey="name" stroke="#9CA3AF" />
              <YAxis stroke="#9CA3AF" />
              <Tooltip contentStyle={{ backgroundColor: '#1F2937', border: 'none' }} />
              <Bar dataKey="value" fill="#3B82F6" />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>
    </div>
  );
};

// Operational Expenses Component
const OperationalExpenses = () => {
  const [expenses, setExpenses] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    date: new Date().toISOString().split('T')[0],
    description: '',
    category: 'suprimentos',
    amount: '',
    responsible_person: ''
  });
  const [filterCategory, setFilterCategory] = useState('');

  useEffect(() => {
    fetchExpenses();
  }, [filterCategory]);

  const fetchExpenses = async () => {
    try {
      const params = filterCategory ? `?category=${filterCategory}` : '';
      const response = await axios.get(`${API}/expenses/operational${params}`);
      setExpenses(response.data);
    } catch (error) {
      console.error('Falha ao buscar despesas:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/expenses/operational/${editingId}`, formData);
      } else {
        await axios.post(`${API}/expenses/operational`, formData);
      }
      resetForm();
      fetchExpenses();
    } catch (error) {
      console.error('Falha ao salvar despesa:', error);
      alert(error.response?.data?.detail || 'Falha ao salvar despesa');
    }
  };

  const handleEdit = (expense) => {
    setFormData({
      date: expense.date,
      description: expense.description,
      category: expense.category,
      amount: expense.amount,
      responsible_person: expense.responsible_person
    });
    setEditingId(expense.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Tem certeza que deseja excluir esta despesa?')) return;
    try {
      await axios.delete(`${API}/expenses/operational/${id}`);
      fetchExpenses();
    } catch (error) {
      console.error('Falha ao excluir despesa:', error);
      alert(error.response?.data?.detail || 'Falha ao excluir despesa');
    }
  };

  const resetForm = () => {
    setFormData({
      date: new Date().toISOString().split('T')[0],
      description: '',
      category: 'suprimentos',
      amount: '',
      responsible_person: ''
    });
    setEditingId(null);
    setShowForm(false);
  };

  const exportToPDF = () => {
    const doc = new jsPDF();
    doc.setFontSize(18);
    doc.text('Relatório de Despesas Operacionais', 14, 22);
    doc.setFontSize(11);
    doc.text(`Gerado em: ${new Date().toLocaleString('pt-BR')}`, 14, 30);
    
    const tableData = expenses.map(exp => [
      exp.date,
      exp.description,
      translateCategory(exp.category),
      `R$ ${exp.amount.toFixed(2)}`,
      exp.responsible_person
    ]);
    
    doc.autoTable({
      startY: 35,
      head: [['Data', 'Descrição', 'Categoria', 'Valor', 'Responsável']],
      body: tableData,
      theme: 'grid',
      headStyles: { fillColor: [59, 130, 246] }
    });
    
    const total = expenses.reduce((sum, exp) => sum + exp.amount, 0);
    const finalY = doc.lastAutoTable.finalY;
    doc.setFontSize(12);
    doc.text(`Total: R$ ${total.toFixed(2)}`, 14, finalY + 10);
    
    doc.save('despesas-operacionais.pdf');
  };

  const exportToExcel = () => {
    const data = expenses.map(exp => ({
      Data: exp.date,
      'Descrição': exp.description,
      Categoria: translateCategory(exp.category),
      Valor: exp.amount,
      'Responsável': exp.responsible_person,
      'Criado por': exp.created_by
    }));
    
    const ws = XLSX.utils.json_to_sheet(data);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Despesas Operacionais');
    XLSX.writeFile(wb, 'despesas-operacionais.xlsx');
  };

  const total = expenses.reduce((sum, exp) => sum + exp.amount, 0);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Despesas Operacionais</h1>
        <div className="flex gap-3">
          <button
            onClick={exportToPDF}
            className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar PDF
          </button>
          <button
            onClick={exportToExcel}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar Excel
          </button>
          <button
            onClick={() => setShowForm(!showForm)}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition"
          >
            {showForm ? 'Cancelar' : '+ Adicionar Despesa'}
          </button>
        </div>
      </div>

      {/* Filter */}
      <div className="bg-gray-800 rounded-lg p-4">
        <label className="block text-gray-300 mb-2">Filtrar por Categoria</label>
        <select
          value={filterCategory}
          onChange={(e) => setFilterCategory(e.target.value)}
          className="bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
        >
          <option value="">Todas as Categorias</option>
          <option value="suprimentos">Suprimentos</option>
          <option value="equipamentos">Equipamentos</option>
          <option value="utilidades">Utilidades</option>
          <option value="manutencao">Manutenção</option>
          <option value="mao_de_obra">Mão de Obra</option>
          <option value="outros">Outros</option>
        </select>
      </div>

      {/* Form */}
      {showForm && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-bold text-white mb-4">
            {editingId ? 'Editar Despesa' : 'Adicionar Nova Despesa'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-gray-300 mb-2">Data</label>
              <input
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Categoria</label>
              <select
                value={formData.category}
                onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              >
                <option value="suprimentos">Suprimentos</option>
                <option value="equipamentos">Equipamentos</option>
                <option value="utilidades">Utilidades</option>
                <option value="manutencao">Manutenção</option>
                <option value="mao_de_obra">Mão de Obra</option>
                <option value="outros">Outros</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <label className="block text-gray-300 mb-2">Descrição</label>
              <input
                type="text"
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Valor (R$)</label>
              <input
                type="number"
                step="0.01"
                value={formData.amount}
                onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Responsável</label>
              <input
                type="text"
                value={formData.responsible_person}
                onChange={(e) => setFormData({ ...formData, responsible_person: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div className="md:col-span-2 flex gap-3">
              <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition"
              >
                {editingId ? 'Atualizar' : 'Adicionar'} Despesa
              </button>
              <button
                type="button"
                onClick={resetForm}
                className="bg-gray-600 hover:bg-gray-700 text-white px-6 py-2 rounded-lg transition"
              >
                Cancelar
              </button>
            </div>
          </form>
        </div>
      )}

      {/* List */}
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-white">Lista de Despesas</h2>
          <div className="text-blue-400 font-bold">Total: R$ {total.toFixed(2)}</div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left text-gray-300 py-3 px-4">Data</th>
                <th className="text-left text-gray-300 py-3 px-4">Descrição</th>
                <th className="text-left text-gray-300 py-3 px-4">Categoria</th>
                <th className="text-left text-gray-300 py-3 px-4">Valor</th>
                <th className="text-left text-gray-300 py-3 px-4">Responsável</th>
                <th className="text-left text-gray-300 py-3 px-4">Ações</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((expense) => (
                <tr key={expense.id} className="border-b border-gray-700 hover:bg-gray-750">
                  <td className="text-gray-300 py-3 px-4">{expense.date}</td>
                  <td className="text-gray-300 py-3 px-4">{expense.description}</td>
                  <td className="text-gray-300 py-3 px-4">
                    <span className="bg-blue-600 px-2 py-1 rounded text-xs">
                      {translateCategory(expense.category)}
                    </span>
                  </td>
                  <td className="text-gray-300 py-3 px-4">R$ {expense.amount.toFixed(2)}</td>
                  <td className="text-gray-300 py-3 px-4">{expense.responsible_person}</td>
                  <td className="text-gray-300 py-3 px-4">
                    <button
                      onClick={() => handleEdit(expense)}
                      className="text-blue-400 hover:text-blue-300 mr-3"
                    >
                      Editar
                    </button>
                    <button
                      onClick={() => handleDelete(expense.id)}
                      className="text-red-400 hover:text-red-300"
                    >
                      Excluir
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {expenses.length === 0 && (
            <p className="text-gray-400 text-center py-8">Nenhuma despesa encontrada</p>
          )}
        </div>
      </div>
    </div>
  );
};

// Additional Expenses Component
const AdditionalExpenses = () => {
  const [expenses, setExpenses] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    date: new Date().toISOString().split('T')[0],
    reason: '',
    amount: ''
  });

  useEffect(() => {
    fetchExpenses();
  }, []);

  const fetchExpenses = async () => {
    try {
      const response = await axios.get(`${API}/expenses/additional`);
      setExpenses(response.data);
    } catch (error) {
      console.error('Falha ao buscar despesas:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/expenses/additional/${editingId}`, formData);
      } else {
        await axios.post(`${API}/expenses/additional`, formData);
      }
      resetForm();
      fetchExpenses();
    } catch (error) {
      console.error('Falha ao salvar despesa:', error);
      alert(error.response?.data?.detail || 'Falha ao salvar despesa');
    }
  };

  const handleEdit = (expense) => {
    setFormData({
      date: expense.date,
      reason: expense.reason,
      amount: expense.amount
    });
    setEditingId(expense.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Tem certeza que deseja excluir esta despesa?')) return;
    try {
      await axios.delete(`${API}/expenses/additional/${id}`);
      fetchExpenses();
    } catch (error) {
      console.error('Falha ao excluir despesa:', error);
      alert(error.response?.data?.detail || 'Falha ao excluir despesa');
    }
  };

  const resetForm = () => {
    setFormData({
      date: new Date().toISOString().split('T')[0],
      reason: '',
      amount: ''
    });
    setEditingId(null);
    setShowForm(false);
  };

  const exportToPDF = () => {
    const doc = new jsPDF();
    doc.setFontSize(18);
    doc.text('Relatório de Despesas Adicionais', 14, 22);
    doc.setFontSize(11);
    doc.text(`Gerado em: ${new Date().toLocaleString('pt-BR')}`, 14, 30);
    
    const tableData = expenses.map(exp => [
      exp.date,
      exp.reason,
      `R$ ${exp.amount.toFixed(2)}`,
      exp.created_by
    ]);
    
    doc.autoTable({
      startY: 35,
      head: [['Data', 'Motivo', 'Valor', 'Criado por']],
      body: tableData,
      theme: 'grid',
      headStyles: { fillColor: [59, 130, 246] }
    });
    
    const total = expenses.reduce((sum, exp) => sum + exp.amount, 0);
    const finalY = doc.lastAutoTable.finalY;
    doc.setFontSize(12);
    doc.text(`Total: R$ ${total.toFixed(2)}`, 14, finalY + 10);
    
    doc.save('despesas-adicionais.pdf');
  };

  const exportToExcel = () => {
    const data = expenses.map(exp => ({
      Data: exp.date,
      Motivo: exp.reason,
      Valor: exp.amount,
      'Criado por': exp.created_by
    }));
    
    const ws = XLSX.utils.json_to_sheet(data);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Despesas Adicionais');
    XLSX.writeFile(wb, 'despesas-adicionais.xlsx');
  };

  const total = expenses.reduce((sum, exp) => sum + exp.amount, 0);
  const currentMonth = new Date().toISOString().slice(0, 7);
  const monthlyTotal = expenses
    .filter(exp => exp.date.startsWith(currentMonth))
    .reduce((sum, exp) => sum + exp.amount, 0);

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Despesas Adicionais</h1>
        <div className="flex gap-3">
          <button
            onClick={exportToPDF}
            className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar PDF
          </button>
          <button
            onClick={exportToExcel}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar Excel
          </button>
          <button
            onClick={() => setShowForm(!showForm)}
            className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition"
          >
            {showForm ? 'Cancelar' : '+ Adicionar Despesa'}
          </button>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="bg-gradient-to-br from-green-600 to-green-800 rounded-lg p-6 shadow-lg">
          <p className="text-green-200 text-sm">Total deste Mês</p>
          <p className="text-3xl font-bold text-white">R$ {monthlyTotal.toFixed(2)}</p>
        </div>
        <div className="bg-gradient-to-br from-blue-600 to-blue-800 rounded-lg p-6 shadow-lg">
          <p className="text-blue-200 text-sm">Total Geral</p>
          <p className="text-3xl font-bold text-white">R$ {total.toFixed(2)}</p>
        </div>
      </div>

      {/* Form */}
      {showForm && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-bold text-white mb-4">
            {editingId ? 'Editar Despesa' : 'Adicionar Nova Despesa'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-gray-300 mb-2">Data</label>
              <input
                type="date"
                value={formData.date}
                onChange={(e) => setFormData({ ...formData, date: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Valor (R$)</label>
              <input
                type="number"
                step="0.01"
                value={formData.amount}
                onChange={(e) => setFormData({ ...formData, amount: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div className="md:col-span-2">
              <label className="block text-gray-300 mb-2">Motivo</label>
              <textarea
                value={formData.reason}
                onChange={(e) => setFormData({ ...formData, reason: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                rows="3"
                required
              />
            </div>
            <div className="md:col-span-2 flex gap-3">
              <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition"
              >
                {editingId ? 'Atualizar' : 'Adicionar'} Despesa
              </button>
              <button
                type="button"
                onClick={resetForm}
                className="bg-gray-600 hover:bg-gray-700 text-white px-6 py-2 rounded-lg transition"
              >
                Cancelar
              </button>
            </div>
          </form>
        </div>
      )}

      {/* List */}
      <div className="bg-gray-800 rounded-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-xl font-bold text-white">Lista de Despesas</h2>
          <div className="text-blue-400 font-bold">Total: R$ {total.toFixed(2)}</div>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left text-gray-300 py-3 px-4">Data</th>
                <th className="text-left text-gray-300 py-3 px-4">Motivo</th>
                <th className="text-left text-gray-300 py-3 px-4">Valor</th>
                <th className="text-left text-gray-300 py-3 px-4">Criado por</th>
                <th className="text-left text-gray-300 py-3 px-4">Ações</th>
              </tr>
            </thead>
            <tbody>
              {expenses.map((expense) => (
                <tr key={expense.id} className="border-b border-gray-700 hover:bg-gray-750">
                  <td className="text-gray-300 py-3 px-4">{expense.date}</td>
                  <td className="text-gray-300 py-3 px-4">{expense.reason}</td>
                  <td className="text-gray-300 py-3 px-4">R$ {expense.amount.toFixed(2)}</td>
                  <td className="text-gray-300 py-3 px-4">{expense.created_by}</td>
                  <td className="text-gray-300 py-3 px-4">
                    <button
                      onClick={() => handleEdit(expense)}
                      className="text-blue-400 hover:text-blue-300 mr-3"
                    >
                      Editar
                    </button>
                    <button
                      onClick={() => handleDelete(expense.id)}
                      className="text-red-400 hover:text-red-300"
                    >
                      Excluir
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {expenses.length === 0 && (
            <p className="text-gray-400 text-center py-8">Nenhuma despesa encontrada</p>
          )}
        </div>
      </div>
    </div>
  );
};

// Settings Component
const Settings = () => {
  const { user } = useAuth();
  const [settings, setSettings] = useState(null);
  const [formData, setFormData] = useState({
    weekly_expense_limit: '',
    monthly_additional_expense_limit: ''
  });

  useEffect(() => {
    fetchSettings();
  }, []);

  const fetchSettings = async () => {
    try {
      const response = await axios.get(`${API}/settings`);
      setSettings(response.data);
      setFormData({
        weekly_expense_limit: response.data.weekly_expense_limit,
        monthly_additional_expense_limit: response.data.monthly_additional_expense_limit
      });
    } catch (error) {
      console.error('Falha ao buscar configurações:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await axios.put(`${API}/settings`, formData);
      alert('Configurações atualizadas com sucesso!');
      fetchSettings();
    } catch (error) {
      console.error('Falha ao atualizar configurações:', error);
      alert(error.response?.data?.detail || 'Falha ao atualizar configurações');
    }
  };

  const isAdmin = user?.role === 'admin';

  if (!settings) {
    return <div className="text-white text-center py-8">Carregando...</div>;
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-white mb-6">Configurações</h1>

      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">Limites de Despesas</h2>
        
        {!isAdmin ? (
          <div className="space-y-4">
            <div>
              <p className="text-gray-300">Limite de Despesas Operacionais Semanais</p>
              <p className="text-2xl text-blue-400 font-bold">R$ {settings.weekly_expense_limit.toFixed(2)}</p>
            </div>
            <div>
              <p className="text-gray-300">Limite de Despesas Adicionais Mensais</p>
              <p className="text-2xl text-blue-400 font-bold">R$ {settings.monthly_additional_expense_limit.toFixed(2)}</p>
            </div>
            <p className="text-yellow-400 text-sm">Apenas administradores podem modificar essas configurações.</p>
          </div>
        ) : (
          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-gray-300 mb-2">Limite de Despesas Operacionais Semanais (R$)</label>
              <input
                type="number"
                step="0.01"
                value={formData.weekly_expense_limit}
                onChange={(e) => setFormData({ ...formData, weekly_expense_limit: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Limite de Despesas Adicionais Mensais (R$)</label>
              <input
                type="number"
                step="0.01"
                value={formData.monthly_additional_expense_limit}
                onChange={(e) => setFormData({ ...formData, monthly_additional_expense_limit: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <button
              type="submit"
              className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition"
            >
              Salvar Configurações
            </button>
          </form>
        )}
      </div>

      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">Informações do Usuário</h2>
        <div className="space-y-2">
          <p className="text-gray-300">Nome de Usuário: <span className="text-white font-bold">{user?.username}</span></p>
          <p className="text-gray-300">Função: <span className="text-blue-400 font-bold uppercase">{user?.role === 'admin' ? 'Administrador' : 'Usuário'}</span></p>
        </div>
      </div>
    </div>
  );
};

// Tools Component
const Tools = () => {
  const { user } = useAuth();
  const [tools, setTools] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [editingId, setEditingId] = useState(null);
  const [formData, setFormData] = useState({
    name: '',
    serial_number: '',
    responsible_person: '',
    status: 'disponivel',
    acquisition_date: new Date().toISOString().split('T')[0]
  });
  const [filterStatus, setFilterStatus] = useState('');
  const [searchTerm, setSearchTerm] = useState('');

  useEffect(() => {
    fetchTools();
  }, [filterStatus, searchTerm]);

  const fetchTools = async () => {
    try {
      const params = new URLSearchParams();
      if (filterStatus) params.append('status', filterStatus);
      if (searchTerm) params.append('search', searchTerm);
      const response = await axios.get(`${API}/tools?${params}`);
      setTools(response.data);
    } catch (error) {
      console.error('Falha ao buscar ferramentas:', error);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      if (editingId) {
        await axios.put(`${API}/tools/${editingId}`, formData);
      } else {
        await axios.post(`${API}/tools`, formData);
      }
      resetForm();
      fetchTools();
    } catch (error) {
      console.error('Falha ao salvar ferramenta:', error);
      alert(error.response?.data?.detail || 'Falha ao salvar ferramenta');
    }
  };

  const handleEdit = (tool) => {
    setFormData({
      name: tool.name,
      serial_number: tool.serial_number,
      responsible_person: tool.responsible_person,
      status: tool.status,
      acquisition_date: tool.acquisition_date
    });
    setEditingId(tool.id);
    setShowForm(true);
  };

  const handleDelete = async (id) => {
    if (!window.confirm('Tem certeza que deseja excluir esta ferramenta?')) return;
    try {
      await axios.delete(`${API}/tools/${id}`);
      fetchTools();
    } catch (error) {
      console.error('Falha ao excluir ferramenta:', error);
      alert(error.response?.data?.detail || 'Falha ao excluir ferramenta');
    }
  };

  const resetForm = () => {
    setFormData({
      name: '',
      serial_number: '',
      responsible_person: '',
      status: 'disponivel',
      acquisition_date: new Date().toISOString().split('T')[0]
    });
    setEditingId(null);
    setShowForm(false);
  };

  const exportToPDF = () => {
    const doc = new jsPDF();
    doc.setFontSize(18);
    doc.text('Relatório de Inventário de Ferramentas', 14, 22);
    doc.setFontSize(11);
    doc.text(`Gerado em: ${new Date().toLocaleString('pt-BR')}`, 14, 30);
    
    const tableData = tools.map(tool => [
      tool.name,
      tool.serial_number,
      tool.responsible_person,
      translateStatus(tool.status),
      tool.acquisition_date
    ]);
    
    doc.autoTable({
      startY: 35,
      head: [['Nome', 'Número de Série', 'Responsável', 'Status', 'Data de Aquisição']],
      body: tableData,
      theme: 'grid',
      headStyles: { fillColor: [59, 130, 246] }
    });
    
    doc.save('inventario-ferramentas.pdf');
  };

  const exportToExcel = () => {
    const data = tools.map(tool => ({
      Nome: tool.name,
      'Número de Série': tool.serial_number,
      'Responsável': tool.responsible_person,
      Status: translateStatus(tool.status),
      'Data de Aquisição': tool.acquisition_date,
      'Criado por': tool.created_by
    }));
    
    const ws = XLSX.utils.json_to_sheet(data);
    const wb = XLSX.utils.book_new();
    XLSX.utils.book_append_sheet(wb, ws, 'Ferramentas');
    XLSX.writeFile(wb, 'inventario-ferramentas.xlsx');
  };

  const isAdmin = user?.role === 'admin';

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center">
        <h1 className="text-3xl font-bold text-white">Inventário de Ferramentas</h1>
        <div className="flex gap-3">
          <button
            onClick={exportToPDF}
            className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar PDF
          </button>
          <button
            onClick={exportToExcel}
            className="bg-green-600 hover:bg-green-700 text-white px-4 py-2 rounded-lg transition"
          >
            Exportar Excel
          </button>
          {isAdmin && (
            <button
              onClick={() => setShowForm(!showForm)}
              className="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-lg transition"
            >
              {showForm ? 'Cancelar' : '+ Adicionar Ferramenta'}
            </button>
          )}
        </div>
      </div>

      {/* Filters */}
      <div className="bg-gray-800 rounded-lg p-4 grid grid-cols-1 md:grid-cols-2 gap-4">
        <div>
          <label className="block text-gray-300 mb-2">Buscar</label>
          <input
            type="text"
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            placeholder="Buscar por nome ou número de série..."
            className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div>
          <label className="block text-gray-300 mb-2">Filtrar por Status</label>
          <select
            value={filterStatus}
            onChange={(e) => setFilterStatus(e.target.value)}
            className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            <option value="">Todos os Status</option>
            <option value="em_uso">Em Uso</option>
            <option value="manutencao">Manutenção</option>
            <option value="disponivel">Disponível</option>
          </select>
        </div>
      </div>

      {/* Form */}
      {showForm && isAdmin && (
        <div className="bg-gray-800 rounded-lg p-6">
          <h2 className="text-xl font-bold text-white mb-4">
            {editingId ? 'Editar Ferramenta' : 'Adicionar Nova Ferramenta'}
          </h2>
          <form onSubmit={handleSubmit} className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="block text-gray-300 mb-2">Nome</label>
              <input
                type="text"
                value={formData.name}
                onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Número de Série</label>
              <input
                type="text"
                value={formData.serial_number}
                onChange={(e) => setFormData({ ...formData, serial_number: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Responsável</label>
              <input
                type="text"
                value={formData.responsible_person}
                onChange={(e) => setFormData({ ...formData, responsible_person: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Status</label>
              <select
                value={formData.status}
                onChange={(e) => setFormData({ ...formData, status: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              >
                <option value="disponivel">Disponível</option>
                <option value="em_uso">Em Uso</option>
                <option value="manutencao">Manutenção</option>
              </select>
            </div>
            <div>
              <label className="block text-gray-300 mb-2">Data de Aquisição</label>
              <input
                type="date"
                value={formData.acquisition_date}
                onChange={(e) => setFormData({ ...formData, acquisition_date: e.target.value })}
                className="w-full bg-gray-700 text-white px-4 py-2 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                required
              />
            </div>
            <div className="md:col-span-2 flex gap-3">
              <button
                type="submit"
                className="bg-blue-600 hover:bg-blue-700 text-white px-6 py-2 rounded-lg transition"
              >
                {editingId ? 'Atualizar' : 'Adicionar'} Ferramenta
              </button>
              <button
                type="button"
                onClick={resetForm}
                className="bg-gray-600 hover:bg-gray-700 text-white px-6 py-2 rounded-lg transition"
              >
                Cancelar
              </button>
            </div>
          </form>
        </div>
      )}

      {/* List */}
      <div className="bg-gray-800 rounded-lg p-6">
        <h2 className="text-xl font-bold text-white mb-4">Lista de Ferramentas ({tools.length})</h2>
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead>
              <tr className="border-b border-gray-700">
                <th className="text-left text-gray-300 py-3 px-4">Nome</th>
                <th className="text-left text-gray-300 py-3 px-4">Número de Série</th>
                <th className="text-left text-gray-300 py-3 px-4">Responsável</th>
                <th className="text-left text-gray-300 py-3 px-4">Status</th>
                <th className="text-left text-gray-300 py-3 px-4">Data de Aquisição</th>
                {isAdmin && <th className="text-left text-gray-300 py-3 px-4">Ações</th>}
              </tr>
            </thead>
            <tbody>
              {tools.map((tool) => (
                <tr key={tool.id} className="border-b border-gray-700 hover:bg-gray-750">
                  <td className="text-gray-300 py-3 px-4">{tool.name}</td>
                  <td className="text-gray-300 py-3 px-4">{tool.serial_number}</td>
                  <td className="text-gray-300 py-3 px-4">{tool.responsible_person}</td>
                  <td className="text-gray-300 py-3 px-4">
                    <span className={`px-2 py-1 rounded text-xs ${
                      tool.status === 'disponivel' ? 'bg-green-600' :
                      tool.status === 'em_uso' ? 'bg-blue-600' : 'bg-orange-600'
                    }`}>
                      {translateStatus(tool.status)}
                    </span>
                  </td>
                  <td className="text-gray-300 py-3 px-4">{tool.acquisition_date}</td>
                  {isAdmin && (
                    <td className="text-gray-300 py-3 px-4">
                      <button
                        onClick={() => handleEdit(tool)}
                        className="text-blue-400 hover:text-blue-300 mr-3"
                      >
                        Editar
                      </button>
                      <button
                        onClick={() => handleDelete(tool.id)}
                        className="text-red-400 hover:text-red-300"
                      >
                        Excluir
                      </button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
          {tools.length === 0 && (
            <p className="text-gray-400 text-center py-8">Nenhuma ferramenta encontrada</p>
          )}
        </div>
      </div>
    </div>
  );
};

// Main App Layout
const MainLayout = () => {
  const [currentPage, setCurrentPage] = useState('dashboard');
  const { user, logout } = useAuth();
  const [sidebarOpen, setSidebarOpen] = useState(true);

  const navigation = [
    { id: 'dashboard', name: 'Painel de Controle', icon: '📊' },
    { id: 'operational', name: 'Despesas Operacionais', icon: '💰' },
    { id: 'tools', name: 'Ferramentas', icon: '🔧' },
    { id: 'additional', name: 'Despesas Adicionais', icon: '📝' },
    { id: 'settings', name: 'Configurações', icon: '⚙️' }
  ];

  const renderPage = () => {
    switch (currentPage) {
      case 'dashboard':
        return <Dashboard />;
      case 'operational':
        return <OperationalExpenses />;
      case 'tools':
        return <Tools />;
      case 'additional':
        return <AdditionalExpenses />;
      case 'settings':
        return <Settings />;
      default:
        return <Dashboard />;
    }
  };

  return (
    <div className="min-h-screen bg-gray-900 flex">
      {/* Sidebar */}
      <div className={`${sidebarOpen ? 'w-64' : 'w-20'} bg-gray-800 transition-all duration-300 flex flex-col`}>
        <div className="p-6 border-b border-gray-700">
          <h1 className={`font-bold text-blue-400 ${sidebarOpen ? 'text-2xl' : 'text-lg'}`}>
            {sidebarOpen ? 'Controle Interno' : 'CI'}
          </h1>
        </div>
        <nav className="flex-1 p-4 space-y-2">
          {navigation.map((item) => (
            <button
              key={item.id}
              onClick={() => setCurrentPage(item.id)}
              className={`w-full flex items-center gap-3 px-4 py-3 rounded-lg transition ${
                currentPage === item.id
                  ? 'bg-blue-600 text-white'
                  : 'text-gray-300 hover:bg-gray-700'
              }`}
            >
              <span className="text-2xl">{item.icon}</span>
              {sidebarOpen && <span>{item.name}</span>}
            </button>
          ))}
        </nav>
        <div className="p-4 border-t border-gray-700">
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="w-full px-4 py-2 text-gray-300 hover:bg-gray-700 rounded-lg transition"
          >
            {sidebarOpen ? '◀' : '▶'}
          </button>
        </div>
      </div>

      {/* Main Content */}
      <div className="flex-1 flex flex-col">
        {/* Header */}
        <header className="bg-gray-800 border-b border-gray-700 px-6 py-4 flex justify-between items-center">
          <div>
            <h2 className="text-xl font-bold text-white">{user?.username}</h2>
            <p className="text-sm text-gray-400">Função: {user?.role === 'admin' ? 'Administrador' : 'Usuário'}</p>
          </div>
          <div className="flex items-center gap-4">
            <NotificationBell />
            <button
              onClick={logout}
              className="bg-red-600 hover:bg-red-700 text-white px-4 py-2 rounded-lg transition"
            >
              Sair
            </button>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 p-6 overflow-auto">
          {renderPage()}
        </main>
      </div>
    </div>
  );
};

// Main App Component
function App() {
  const { isAuthenticated } = useAuth();

  return isAuthenticated ? <MainLayout /> : <AuthPage />;
}

function AppWrapper() {
  return (
    <AuthProvider>
      <App />
    </AuthProvider>
  );
}

export default AppWrapper;
