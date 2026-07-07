import { motion } from 'framer-motion';
import useAuth from '../hooks/useAuth';
import { LogOut, Wallet } from 'lucide-react';
import { Link } from 'react-router-dom';

/**
 * Navbar — Glass strip at top with logo, user info, and logout.
 *
 * VISUAL HOW-IT-WORKS:
 * • glass-strong                          → higher opacity glass for the bar
 * • sticky top-0 z-50                     → always visible during scroll
 * • Outfit 800 weight on logo             → high-fashion fintech brand feel
 * • Rose gradient on "It"                 → accent color draws eye to brand
 */
const Navbar = () => {
  const { user, logout } = useAuth();

  return (
    <motion.nav
      initial={{ y: -60, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ type: 'spring', stiffness: 200, damping: 20 }}
      className="sticky top-0 z-50 glass-strong px-6 py-4"
    >
      <div className="max-w-6xl mx-auto flex items-center justify-between">
        {/* Logo */}
        <Link to="/" className="flex items-center gap-3 cursor-pointer">
          <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-cyber-pink to-cyber-pink-dark flex items-center justify-center shadow-glow">
            <Wallet size={20} className="text-white" />
          </div>
          <h1 className="font-display font-extrabold text-2xl tracking-tight text-white">
            Split<span className="text-gradient">It</span>
          </h1>
        </Link>

        {/* User Info + Logout */}
        <div className="flex items-center gap-4">
          <div className="hidden sm:block text-right">
            <p className="text-sm font-semibold text-white">{user?.name}</p>
            <p className="text-xs text-gray-400">{user?.email}</p>
          </div>

          {/* Avatar */}
          <div className="w-10 h-10 rounded-full bg-gradient-to-br from-cyber-pink to-neon-mint flex items-center justify-center text-white font-bold text-sm">
            {user?.name?.charAt(0)?.toUpperCase() || 'U'}
          </div>

          {/* Logout */}
          <motion.button
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.9 }}
            onClick={logout}
            className="glass rounded-xl p-2.5 text-gray-400 hover:text-cyber-pink transition-colors cursor-pointer"
            title="Logout"
          >
            <LogOut size={18} />
          </motion.button>
        </div>
      </div>
    </motion.nav>
  );
};

export default Navbar;
