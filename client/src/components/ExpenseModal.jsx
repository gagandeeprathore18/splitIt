import { useState, useEffect } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { X, Plus, Search, UserPlus, Trash2 } from 'lucide-react';
import AnimatedButton from './AnimatedButton';
import api from '../api/axios';
import useAuth from '../hooks/useAuth';

/**
 * ExpenseModal — Overlay for adding/editing expenses.
 *
 * VISUAL HOW-IT-WORKS:
 * • AnimatePresence wraps the whole modal for mount/unmount anim
 * • Backdrop: dark overlay with fade in
 * • Modal card: glass surface, slides up from y:40
 * • Form inputs use glass-input class → frosted + focus glow
 * • User search: live search by email with debounce
 */

const categories = [
  { value: 'food', label: '🍕 Food' },
  { value: 'transport', label: '🚗 Transport' },
  { value: 'rent', label: '🏠 Rent' },
  { value: 'utilities', label: '⚡ Utilities' },
  { value: 'entertainment', label: '🎮 Entertainment' },
  { value: 'other', label: '📦 Other' },
];

const ExpenseModal = ({ isOpen, onClose, onSubmit, editingExpense = null }) => {
  const { user } = useAuth();
  const [description, setDescription] = useState('');
  const [amount, setAmount] = useState('');
  const [category, setCategory] = useState('other');
  const [splitWith, setSplitWith] = useState([]);
  const [searchEmail, setSearchEmail] = useState('');
  const [searchResults, setSearchResults] = useState([]);
  const [searching, setSearching] = useState(false);
  const [splitType, setSplitType] = useState('equal'); // 'equal' | 'custom'
  const [submitting, setSubmitting] = useState(false);

  // Populate form when editing
  useEffect(() => {
    if (editingExpense) {
      setDescription(editingExpense.description || '');
      setAmount(String(editingExpense.amount || ''));
      setCategory(editingExpense.category || 'other');
      
      const currentUserId = user?.id || user?._id;
      
      const existingSplits = (editingExpense.splitWith || [])
        .filter((s) => {
          const sId = s.user?.id || s.user?._id || s.user;
          return sId !== currentUserId;
        })
        .map((s) => ({
          user: s.user?.id || s.user?._id || s.user,
          name: s.user?.name || 'Unknown',
          email: s.user?.email || '',
          share: s.share || 0,
        }));
      setSplitWith(existingSplits);
    } else {
      resetForm();
    }
  }, [editingExpense, isOpen, user]);

  const resetForm = () => {
    setDescription('');
    setAmount('');
    setCategory('other');
    setSplitWith([]);
    setSearchEmail('');
    setSearchResults([]);
    setSplitType('equal');
  };

  // Search users by email
  const handleSearch = async (query) => {
    setSearchEmail(query);
    if (query.length < 3) {
      setSearchResults([]);
      return;
    }
    try {
      setSearching(true);
      const { data } = await api.get(`/auth/users/search?email=${query}`);
      // Filter out already-added users and the current user
      const addedIds = splitWith.map((s) => s.user);
      const currentUserId = user?.id || user?._id;
      setSearchResults(data.filter((u) => {
        const uid = u.id || u._id;
        return !addedIds.includes(uid) && uid !== currentUserId;
      }));
    } catch {
      setSearchResults([]);
    } finally {
      setSearching(false);
    }
  };

  // Add user to split
  const addUser = (foundUser) => {
    const uid = foundUser.id || foundUser._id;
    if (splitWith.some((s) => s.user === uid)) return;
    setSplitWith([
      ...splitWith,
      { user: uid, name: foundUser.name, email: foundUser.email, share: 0 },
    ]);
    setSearchEmail('');
    setSearchResults([]);
  };

  // Remove user from split
  const removeUser = (userId) => {
    setSplitWith(splitWith.filter((s) => s.user !== userId));
  };

  // Recalculate equal shares whenever amount or members change
  useEffect(() => {
    if (splitType === 'equal' && amount && splitWith.length > 0) {
      const totalPeople = splitWith.length + 1; // +1 for the payer
      const share = Math.round((parseFloat(amount) / totalPeople) * 100) / 100;
      setSplitWith((prev) =>
        prev.map((s) => ({ ...s, share }))
      );
    }
  }, [amount, splitWith.length, splitType]);

  // Handle custom share change
  const handleShareChange = (userId, value) => {
    setSplitWith((prev) =>
      prev.map((s) => (s.user === userId ? { ...s, share: parseFloat(value) || 0 } : s))
    );
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!description || !amount || splitWith.length === 0) return;

    setSubmitting(true);
    try {
      const currentUserId = user?.id || user?._id;
      const totalAmount = parseFloat(amount);
      const othersTotal = splitWith.reduce((sum, s) => sum + s.share, 0);
      const payerShare = totalAmount - othersTotal;

      const payloadSplitWith = splitWith.map((s) => ({ user: s.user, share: s.share }));
      
      // If payer has a share, they need to be in the splitWith array for backend validation
      if (payerShare > 0.005) {
        payloadSplitWith.push({
          user: currentUserId,
          share: payerShare,
        });
      }

      const payload = {
        description,
        amount: totalAmount,
        paidBy: currentUserId,
        splitWith: payloadSplitWith,
        category,
      };

      await onSubmit(payload, editingExpense?.id || editingExpense?._id);
      resetForm();
      onClose();
    } catch (err) {
      console.error('Submit error:', err);
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <AnimatePresence>
      {isOpen && (
        <>
          {/* Backdrop */}
          <motion.div
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            onClick={onClose}
            className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50"
          />

          {/* Modal Centering Wrapper */}
          <div className="fixed inset-0 z-50 flex items-center justify-center p-4 pointer-events-none">
            {/* Modal */}
            <motion.div
              initial={{ opacity: 0, y: 40, scale: 0.95 }}
              animate={{ opacity: 1, y: 0, scale: 1 }}
              exit={{ opacity: 0, y: 40, scale: 0.95 }}
              transition={{ type: 'spring', stiffness: 300, damping: 25 }}
              className="w-full max-w-lg max-h-[90vh] overflow-y-auto pointer-events-auto"
            >
              <div className="glass-strong rounded-4xl p-6 sm:p-8 shadow-glass">
              {/* Header */}
              <div className="flex items-center justify-between mb-6">
                <h2 className="font-display font-extrabold text-2xl text-white tracking-tight">
                  {editingExpense ? 'Edit Expense' : 'New Expense'}
                </h2>
                <motion.button
                  whileHover={{ scale: 1.1, rotate: 90 }}
                  whileTap={{ scale: 0.9 }}
                  onClick={onClose}
                  className="glass rounded-xl p-2 text-gray-400 hover:text-white transition-colors cursor-pointer"
                >
                  <X size={20} />
                </motion.button>
              </div>

              <form onSubmit={handleSubmit} className="space-y-5">
                {/* Description */}
                <div>
                  <label className="block text-sm font-medium text-gray-400 mb-2">
                    Description
                  </label>
                  <input
                    type="text"
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    placeholder="e.g., Dinner at Zomato"
                    className="glass-input w-full rounded-2xl px-4 py-3 text-white placeholder-gray-500"
                    required
                  />
                </div>

                {/* Amount + Category Row */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      Amount (₹)
                    </label>
                    <input
                      type="number"
                      value={amount}
                      onChange={(e) => setAmount(e.target.value)}
                      placeholder="1200"
                      min="0.01"
                      step="0.01"
                      className="glass-input w-full rounded-2xl px-4 py-3 text-white placeholder-gray-500"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-400 mb-2">
                      Category
                    </label>
                    <select
                      value={category}
                      onChange={(e) => setCategory(e.target.value)}
                      className="glass-input w-full rounded-2xl px-4 py-3 text-white bg-transparent cursor-pointer"
                    >
                      {categories.map((cat) => (
                        <option
                          key={cat.value}
                          value={cat.value}
                          className="bg-charcoal text-white"
                        >
                          {cat.label}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>

                {/* Split Type Toggle */}
                <div>
                  <label className="block text-sm font-medium text-gray-400 mb-2">
                    Split Type
                  </label>
                  <div className="flex gap-2">
                    {['equal', 'custom'].map((type) => (
                      <button
                        key={type}
                        type="button"
                        onClick={() => setSplitType(type)}
                        className={`px-4 py-2 rounded-xl text-sm font-medium transition-all cursor-pointer ${
                          splitType === type
                            ? 'bg-cyber-pink text-white shadow-glow'
                            : 'glass text-gray-400 hover:text-white'
                        }`}
                      >
                        {type === 'equal' ? 'Split Equally' : 'Custom Amounts'}
                      </button>
                    ))}
                  </div>
                </div>

                {/* User search */}
                <div>
                  <label className="block text-sm font-medium text-gray-400 mb-2">
                    Split With
                  </label>
                  <div className="relative">
                    <Search
                      size={16}
                      className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500"
                    />
                    <input
                      type="text"
                      value={searchEmail}
                      onChange={(e) => handleSearch(e.target.value)}
                      placeholder="Search by email..."
                      className="glass-input w-full rounded-2xl pl-10 pr-4 py-3 text-white placeholder-gray-500"
                    />
                  </div>

                  {/* Search Results Dropdown */}
                  <AnimatePresence>
                    {searchResults.length > 0 && (
                      <motion.div
                        initial={{ opacity: 0, y: -10 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: -10 }}
                        className="glass rounded-2xl mt-2 overflow-hidden"
                      >
                        {searchResults.map((foundUser) => (
                          <button
                            key={foundUser.id || foundUser._id}
                            type="button"
                            onClick={() => addUser(foundUser)}
                            className="w-full flex items-center gap-3 px-4 py-3 hover:bg-white/10 transition-colors cursor-pointer text-left"
                          >
                            <UserPlus size={16} className="text-neon-mint flex-shrink-0" />
                            <div className="min-w-0">
                              <p className="text-white text-sm font-medium truncate">
                                {foundUser.name}
                              </p>
                              <p className="text-gray-400 text-xs truncate">
                                {foundUser.email}
                              </p>
                            </div>
                          </button>
                        ))}
                      </motion.div>
                    )}
                  </AnimatePresence>
                </div>

                {/* Split Members */}
                <AnimatePresence>
                  {splitWith.length > 0 && (
                    <motion.div
                      initial={{ opacity: 0, height: 0 }}
                      animate={{ opacity: 1, height: 'auto' }}
                      exit={{ opacity: 0, height: 0 }}
                      className="space-y-2"
                    >
                      {/* Current user (payer) */}
                      <div className="glass rounded-2xl px-4 py-3 flex items-center gap-3">
                        <div className="w-8 h-8 rounded-full bg-gradient-to-br from-cyber-pink to-neon-mint flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                          {user?.name?.charAt(0)?.toUpperCase()}
                        </div>
                        <div className="flex-1 min-w-0">
                          <p className="text-white text-sm font-medium truncate">
                            {user?.name} (You — Payer)
                          </p>
                        </div>
                        {splitType === 'custom' && amount && (
                          <p className="text-neon-mint text-sm font-semibold flex-shrink-0">
                            ₹
                            {(
                              parseFloat(amount) -
                              splitWith.reduce((s, m) => s + m.share, 0)
                            ).toFixed(2)}
                          </p>
                        )}
                        {splitType === 'equal' && amount && splitWith.length > 0 && (
                          <p className="text-neon-mint text-sm font-semibold flex-shrink-0">
                            ₹
                            {(
                              parseFloat(amount) / (splitWith.length + 1)
                            ).toFixed(2)}
                          </p>
                        )}
                      </div>

                      {/* Split members */}
                      {splitWith.map((member) => (
                        <motion.div
                          key={member.user}
                          initial={{ opacity: 0, x: -20 }}
                          animate={{ opacity: 1, x: 0 }}
                          exit={{ opacity: 0, x: 20 }}
                          className="glass rounded-2xl px-4 py-3 flex items-center gap-3"
                        >
                          <div className="w-8 h-8 rounded-full bg-charcoal-light flex items-center justify-center text-white text-xs font-bold flex-shrink-0">
                            {member.name?.charAt(0)?.toUpperCase()}
                          </div>
                          <div className="flex-1 min-w-0">
                            <p className="text-white text-sm font-medium truncate">
                              {member.name}
                            </p>
                            <p className="text-gray-500 text-xs truncate">
                              {member.email}
                            </p>
                          </div>

                          {splitType === 'custom' ? (
                            <input
                              type="number"
                              value={member.share || ''}
                              onChange={(e) =>
                                handleShareChange(member.user, e.target.value)
                              }
                              placeholder="₹"
                              className="glass-input w-20 rounded-xl px-2 py-1 text-sm text-white text-right"
                              min="0.01"
                              step="0.01"
                            />
                          ) : (
                            <p className="text-gray-300 text-sm font-medium flex-shrink-0">
                              ₹{member.share?.toFixed(2)}
                            </p>
                          )}

                          <motion.button
                            type="button"
                            whileHover={{ scale: 1.15 }}
                            whileTap={{ scale: 0.9 }}
                            onClick={() => removeUser(member.user)}
                            className="text-gray-500 hover:text-cyber-pink transition-colors cursor-pointer flex-shrink-0"
                          >
                            <Trash2 size={16} />
                          </motion.button>
                        </motion.div>
                      ))}
                    </motion.div>
                  )}
                </AnimatePresence>

                {/* Submit */}
                <AnimatedButton
                  type="submit"
                  fullWidth
                  disabled={submitting || !description || !amount || splitWith.length === 0}
                  className="mt-4"
                >
                  {submitting ? (
                    <span className="flex items-center justify-center gap-2">
                      <motion.span
                        animate={{ rotate: 360 }}
                        transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
                        className="inline-block w-5 h-5 border-2 border-white/30 border-t-white rounded-full"
                      />
                      Saving...
                    </span>
                  ) : editingExpense ? (
                    'Update Expense'
                  ) : (
                    <span className="flex items-center justify-center gap-2">
                      <Plus size={18} />
                      Add Expense
                    </span>
                  )}
                </AnimatedButton>
              </form>
            </div>
          </motion.div>
          </div>
        </>
      )}
    </AnimatePresence>
  );
};

export default ExpenseModal;
