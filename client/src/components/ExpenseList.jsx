import { motion, AnimatePresence } from 'framer-motion';
import {
  Utensils,
  Car,
  Home,
  Zap,
  Gamepad2,
  MoreHorizontal,
  Trash2,
  Pencil,
} from 'lucide-react';

/**
 * ExpenseList — Scrollable feed of expense items.
 *
 * VISUAL HOW-IT-WORKS:
 * • Each item: glass surface with subtle left border accent
 * • Category icon in a tinted pill                         → quick visual scan
 * • AnimatePresence + layout animations                    → smooth add/remove
 * • Stagger children                                       → cascading reveal
 */

const categoryIcons = {
  food: { icon: Utensils, color: 'text-orange-400', bg: 'bg-orange-400/15' },
  transport: { icon: Car, color: 'text-blue-400', bg: 'bg-blue-400/15' },
  rent: { icon: Home, color: 'text-purple-400', bg: 'bg-purple-400/15' },
  utilities: { icon: Zap, color: 'text-yellow-400', bg: 'bg-yellow-400/15' },
  entertainment: { icon: Gamepad2, color: 'text-pink-400', bg: 'bg-pink-400/15' },
  other: { icon: MoreHorizontal, color: 'text-gray-400', bg: 'bg-gray-400/15' },
};

const ExpenseList = ({ expenses, loading, currentUserId, onEdit, onDelete }) => {
  if (loading) {
    return (
      <div className="space-y-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="glass rounded-3xl p-5 animate-pulse h-24" />
        ))}
      </div>
    );
  }

  if (!expenses || expenses.length === 0) {
    return (
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        className="glass rounded-4xl p-12 text-center"
      >
        <p className="text-6xl mb-4">💸</p>
        <p className="text-gray-400 text-lg font-medium">No expenses yet</p>
        <p className="text-gray-500 text-sm mt-1">
          Tap the + button to add your first expense
        </p>
      </motion.div>
    );
  }

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.06 },
    },
  };

  const item = {
    hidden: { opacity: 0, y: 15 },
    show: { opacity: 1, y: 0 },
  };

  return (
    <motion.div
      variants={container}
      initial="hidden"
      animate="show"
      className="space-y-3"
    >
      <AnimatePresence mode="popLayout">
        {expenses.map((expense) => {
          const cat = categoryIcons[expense.category] || categoryIcons.other;
          const Icon = cat.icon;
          const isCreator = expense.createdBy === currentUserId ||
            expense.paidBy?.id === currentUserId ||
            expense.paidBy?._id === currentUserId;
          const paidByName = expense.paidBy?.name || 'Unknown';
          const date = new Date(expense.date).toLocaleDateString('en-IN', {
            day: 'numeric',
            month: 'short',
          });

          return (
            <motion.div
              key={expense.id || expense._id}
              variants={item}
              layout
              exit={{ opacity: 0, x: -100 }}
              className="glass rounded-3xl p-5 flex items-center gap-4 group hover:bg-glass-hover transition-all duration-300"
            >
              {/* Category Icon */}
              <div
                className={`w-12 h-12 rounded-2xl flex items-center justify-center flex-shrink-0 ${cat.bg}`}
              >
                <Icon size={22} className={cat.color} />
              </div>

              {/* Details */}
              <div className="flex-1 min-w-0">
                <p className="text-white font-semibold truncate">
                  {expense.description}
                </p>
                <p className="text-gray-400 text-sm">
                  Paid by{' '}
                  <span className="text-gray-300 font-medium">{paidByName}</span>
                  {' · '}
                  {date}
                </p>
              </div>

              {/* Amount */}
              <div className="text-right flex-shrink-0">
                <p className="font-display font-bold text-xl text-white">
                  ₹{expense.amount?.toLocaleString('en-IN')}
                </p>
                <p className="text-xs text-gray-500">
                  {expense.splitWith?.length || 0} people
                </p>
              </div>

              {/* Actions (visible on hover) */}
              {isCreator && (
                <div className="flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity flex-shrink-0">
                  <motion.button
                    whileHover={{ scale: 1.15 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => onEdit(expense)}
                    className="p-2 rounded-xl hover:bg-white/10 text-gray-400 hover:text-white transition-colors cursor-pointer"
                  >
                    <Pencil size={16} />
                  </motion.button>
                  <motion.button
                    whileHover={{ scale: 1.15 }}
                    whileTap={{ scale: 0.9 }}
                    onClick={() => onDelete(expense.id || expense._id)}
                    className="p-2 rounded-xl hover:bg-cyber-pink/20 text-gray-400 hover:text-cyber-pink transition-colors cursor-pointer"
                  >
                    <Trash2 size={16} />
                  </motion.button>
                </div>
              )}
            </motion.div>
          );
        })}
      </AnimatePresence>
    </motion.div>
  );
};

export default ExpenseList;
