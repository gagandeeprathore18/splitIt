import { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import { Plus, BarChart3, Receipt } from 'lucide-react';
import Navbar from '../components/Navbar';
import GlassCard from '../components/GlassCard';
import BalanceSummary from '../components/BalanceSummary';
import ExpenseList from '../components/ExpenseList';
import ExpenseModal from '../components/ExpenseModal';
import useAuth from '../hooks/useAuth';
import api from '../api/axios';
import toast from 'react-hot-toast';

/**
 * Dashboard — Main authenticated screen.
 *
 * VISUAL HOW-IT-WORKS:
 * • Section headers: Outfit 800, tight tracking  → fintech brand
 * • Balance cards: horizontal scroll               → mobile-friendly
 * • Expense feed: vertical list with stagger       → cascading reveal
 * • FAB: Rose gradient, bottom-right fixed         → primary CTA
 * • Three floating orbs                             → ambient decoration
 */
const Dashboard = () => {
  const { user } = useAuth();
  const [expenses, setExpenses] = useState([]);
  const [balances, setBalances] = useState([]);
  const [loadingExpenses, setLoadingExpenses] = useState(true);
  const [loadingBalances, setLoadingBalances] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  const [editingExpense, setEditingExpense] = useState(null);

  const fetchExpenses = useCallback(async () => {
    try {
      setLoadingExpenses(true);
      const { data } = await api.get('/expenses');
      setExpenses(data);
    } catch (err) {
      toast.error('Failed to load expenses');
    } finally {
      setLoadingExpenses(false);
    }
  }, []);

  const fetchBalances = useCallback(async () => {
    try {
      setLoadingBalances(true);
      const { data } = await api.get('/expenses/balances');
      setBalances(data);
    } catch (err) {
      toast.error('Failed to load balances');
    } finally {
      setLoadingBalances(false);
    }
  }, []);

  useEffect(() => {
    fetchExpenses();
    fetchBalances();
  }, [fetchExpenses, fetchBalances]);

  const handleSubmitExpense = async (payload, expenseId) => {
    try {
      if (expenseId) {
        await api.put(`/expenses/${expenseId}`, payload);
        toast.success('Expense updated!');
      } else {
        await api.post('/expenses', payload);
        toast.success('Expense added!');
      }
      fetchExpenses();
      fetchBalances();
    } catch (err) {
      const msg = err.response?.data?.error || 'Failed to save expense';
      toast.error(msg);
      throw err;
    }
  };

  const handleDelete = async (expenseId) => {
    try {
      await api.delete(`/expenses/${expenseId}`);
      toast.success('Expense deleted');
      fetchExpenses();
      fetchBalances();
    } catch (err) {
      toast.error('Failed to delete expense');
    }
  };

  const handleEdit = (expense) => {
    setEditingExpense(expense);
    setModalOpen(true);
  };

  const openNewExpense = () => {
    setEditingExpense(null);
    setModalOpen(true);
  };

  // Stats
  const totalExpenses = expenses.reduce((sum, e) => sum + (e.amount || 0), 0);
  const youOweTotal = balances
    .filter((b) => b.direction === 'you_owe')
    .reduce((sum, b) => sum + b.amount, 0);
  const owedToYouTotal = balances
    .filter((b) => b.direction === 'owes_you')
    .reduce((sum, b) => sum + b.amount, 0);

  return (
    <div className="min-h-screen relative">
      {/* Background Orbs */}
      
      
      

      <Navbar />

      <main className="max-w-6xl mx-auto px-4 sm:px-6 py-8 relative z-10">
        {/* Welcome */}
        <motion.div
          initial={{ opacity: 0, y: 20 }}
          animate={{ opacity: 1, y: 0 }}
          className="mb-8"
        >
          <h2 className="font-display font-extrabold text-3xl sm:text-4xl tracking-tight text-white">
            Hey, {user?.name?.split(' ')[0]} 👋
          </h2>
          <p className="text-gray-400 mt-1">Here&apos;s your expense overview</p>
        </motion.div>

        {/* Quick Stats Row */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mb-8">
          <GlassCard delay={0.1} className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-cyber-pink/15 flex items-center justify-center">
              <Receipt size={22} className="text-cyber-pink" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">Total Spent</p>
              <p className="font-display font-bold text-2xl text-white">
                ₹{totalExpenses.toLocaleString('en-IN')}
              </p>
            </div>
          </GlassCard>

          <GlassCard delay={0.2} className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-neon-mint/15 flex items-center justify-center">
              <BarChart3 size={22} className="text-neon-mint" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">Owed to You</p>
              <p className="font-display font-bold text-2xl text-neon-mint">
                ₹{owedToYouTotal.toLocaleString('en-IN')}
              </p>
            </div>
          </GlassCard>

          <GlassCard delay={0.3} className="flex items-center gap-4">
            <div className="w-12 h-12 rounded-2xl bg-cyber-pink/15 flex items-center justify-center">
              <BarChart3 size={22} className="text-cyber-pink" />
            </div>
            <div>
              <p className="text-gray-400 text-sm">You Owe</p>
              <p className="font-display font-bold text-2xl text-cyber-pink">
                ₹{youOweTotal.toLocaleString('en-IN')}
              </p>
            </div>
          </GlassCard>
        </div>

        {/* Balances Section */}
        <div className="mb-8">
          <h3 className="font-display font-bold text-xl text-white mb-4 tracking-tight">
            Balances
          </h3>
          <BalanceSummary balances={balances} loading={loadingBalances} />
        </div>

        {/* Expenses Section */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-display font-bold text-xl text-white tracking-tight">
              Recent Expenses
            </h3>
            <span className="text-gray-500 text-sm">{expenses.length} total</span>
          </div>
          <ExpenseList
            expenses={expenses}
            loading={loadingExpenses}
            currentUserId={user?.id}
            onEdit={handleEdit}
            onDelete={handleDelete}
          />
        </div>
      </main>

      {/* FAB — Floating Action Button */}
      <motion.button
        whileHover={{ scale: 1.1 }}
        whileTap={{ scale: 0.9 }}
        onClick={openNewExpense}
        className="fixed bottom-8 right-8 w-16 h-16 rounded-full bg-gradient-to-br from-cyber-pink to-cyber-pink-dark shadow-glow flex items-center justify-center text-white z-40 cursor-pointer"
      >
        <Plus size={28} strokeWidth={2.5} />
      </motion.button>

      {/* Expense Modal */}
      <ExpenseModal
        isOpen={modalOpen}
        onClose={() => {
          setModalOpen(false);
          setEditingExpense(null);
        }}
        onSubmit={handleSubmitExpense}
        editingExpense={editingExpense}
      />
    </div>
  );
};

export default Dashboard;
