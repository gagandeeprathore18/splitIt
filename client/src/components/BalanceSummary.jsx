import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown } from 'lucide-react';
import GlassCard from './GlassCard';

/**
 * BalanceSummary — Horizontal cards showing who-owes-whom.
 *
 * VISUAL HOW-IT-WORKS:
 * • Rose-tinted glass for "you_owe" cards    → danger/debt signifier
 * • Emerald-tinted glass for "owes_you"      → positive/credit signifier
 * • Staggered entrance via delayChildren     → cinematic reveal
 * • TrendingUp / TrendingDown icons          → at-a-glance direction
 */
const BalanceSummary = ({ balances, loading }) => {
  if (loading) {
    return (
      <div className="flex gap-4 overflow-x-auto pb-4 px-1">
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            className="glass rounded-4xl p-6 min-w-[260px] animate-pulse h-36"
          />
        ))}
      </div>
    );
  }

  if (!balances || balances.length === 0) {
    return (
      <GlassCard className="text-center py-10">
        <p className="text-gray-400 text-lg">All settled up! 🎉</p>
        <p className="text-gray-500 text-sm mt-2">
          No outstanding balances. Add an expense to get started.
        </p>
      </GlassCard>
    );
  }

  const container = {
    hidden: { opacity: 0 },
    show: {
      opacity: 1,
      transition: { staggerChildren: 0.1 },
    },
  };

  const item = {
    hidden: { opacity: 0, x: -20 },
    show: { opacity: 1, x: 0 },
  };

  return (
    <motion.div
      variants={container}
      initial="hidden"
      animate="show"
      className="flex gap-6 overflow-x-auto p-8 -m-8 scrollbar-none"
    >
      {balances.map((balance, index) => {
        const isOwed = balance.direction === 'owes_you';
        return (
          <motion.div
            key={balance.user.id || index}
            variants={item}
            className={`min-w-[260px] flex-shrink-0 rounded-4xl p-6 shadow-glass border ${
              isOwed
                ? 'bg-neon-mint/10 border-neon-mint/20 shadow-glow-mint'
                : 'bg-cyber-pink/10 border-cyber-pink/20 shadow-glow'
            }`}
          >
            <div className="flex items-start justify-between mb-4">
              <div
                className={`w-10 h-10 rounded-2xl flex items-center justify-center ${
                  isOwed ? 'bg-neon-mint/20' : 'bg-cyber-pink/20'
                }`}
              >
                {isOwed ? (
                  <TrendingUp size={20} className="text-neon-mint" />
                ) : (
                  <TrendingDown size={20} className="text-cyber-pink" />
                )}
              </div>
              <span
                className={`text-xs font-semibold uppercase tracking-wider ${
                  isOwed ? 'text-neon-mint' : 'text-cyber-pink'
                }`}
              >
                {isOwed ? 'Owes You' : 'You Owe'}
              </span>
            </div>

            <p className="text-white font-semibold text-lg truncate">
              {balance.user.name}
            </p>
            <p className="text-gray-400 text-xs truncate mb-3">
              {balance.user.email}
            </p>

            <p
              className={`font-display font-extrabold text-3xl tracking-tight ${
                isOwed ? 'text-neon-mint' : 'text-cyber-pink'
              }`}
            >
              ₹{balance.amount.toLocaleString('en-IN')}
            </p>
          </motion.div>
        );
      })}
    </motion.div>
  );
};

export default BalanceSummary;
