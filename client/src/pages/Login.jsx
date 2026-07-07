import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Mail, Lock, User, ArrowRight, Eye, EyeOff } from 'lucide-react';
import useAuth from '../hooks/useAuth';
import AnimatedButton from '../components/AnimatedButton';
import { Link, useSearchParams } from 'react-router-dom';
import toast from 'react-hot-toast';

/**
 * Login Page — Auth screen with Login/Signup toggle.
 *
 * VISUAL HOW-IT-WORKS:
 * • Centered glass card on dark gradient BG          → premium feel
 * • Logo "SplitIt" in Outfit 900, tight tracking     → high-fashion fintech
 * • Tab switcher with animated underline             → smooth mode toggle
 * • AnimatePresence on form swap                     → slide transition
 * • Three floating orbs in background                → ambient decoration
 */
const Login = () => {
  const { login, signup } = useAuth();
  const [searchParams] = useSearchParams();
  const [isLogin, setIsLogin] = useState(searchParams.get('mode') !== 'signup');
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (isLogin) {
        await login(email, password);
        toast.success('Welcome back!');
      } else {
        await signup(name, email, password);
        toast.success('Account created!');
      }
    } catch (err) {
      const msg = err.response?.data?.error || err.response?.data?.errors?.[0]?.msg || 'Something went wrong';
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center p-4 relative overflow-hidden">
      {/* Background Orbs */}
      
      
      

      <motion.div
        initial={{ opacity: 0, y: 30, scale: 0.95 }}
        animate={{ opacity: 1, y: 0, scale: 1 }}
        transition={{ type: 'spring', stiffness: 200, damping: 20 }}
        className="glass-strong rounded-4xl p-8 sm:p-10 w-full max-w-md shadow-glass relative z-10"
      >
        {/* Logo */}
        <Link to="/" className="text-center mb-8 block cursor-pointer">
          <motion.h1
            initial={{ opacity: 0, y: -10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.2 }}
            className="font-display font-black text-5xl tracking-tighter text-white mb-2"
          >
            Split<span className="text-gradient">It</span>
          </motion.h1>
          <motion.p
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
            className="text-gray-400 text-sm"
          >
            Split expenses, not friendships
          </motion.p>
        </Link>

        {/* Tab Switcher */}
        <div className="relative flex mb-8 glass rounded-2xl p-1">
          <motion.div
            className="absolute inset-y-1 rounded-xl bg-cyber-pink shadow-glow"
            style={{ width: '50%' }}
            animate={{ x: isLogin ? 0 : '100%' }}
            transition={{ type: 'spring', stiffness: 350, damping: 30 }}
          />
          <button
            type="button"
            onClick={() => setIsLogin(true)}
            className={`relative z-10 flex-1 py-2.5 text-sm font-semibold rounded-xl transition-colors cursor-pointer ${
              isLogin ? 'text-white' : 'text-gray-400'
            }`}
          >
            Login
          </button>
          <button
            type="button"
            onClick={() => setIsLogin(false)}
            className={`relative z-10 flex-1 py-2.5 text-sm font-semibold rounded-xl transition-colors cursor-pointer ${
              !isLogin ? 'text-white' : 'text-gray-400'
            }`}
          >
            Sign Up
          </button>
        </div>

        {/* Form */}
        <form onSubmit={handleSubmit} className="space-y-4">
          <AnimatePresence mode="wait">
            {!isLogin && (
              <motion.div
                key="name-field"
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: 'auto' }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.2 }}
              >
                <div className="relative">
                  <User
                    size={16}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500"
                  />
                  <input
                    type="text"
                    value={name}
                    onChange={(e) => setName(e.target.value)}
                    placeholder="Full Name"
                    className="glass-input w-full rounded-2xl pl-11 pr-4 py-3.5 text-white placeholder-gray-500"
                    required={!isLogin}
                  />
                </div>
              </motion.div>
            )}
          </AnimatePresence>

          <div className="relative">
            <Mail
              size={16}
              className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500"
            />
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Email"
              className="glass-input w-full rounded-2xl pl-11 pr-4 py-3.5 text-white placeholder-gray-500"
              required
            />
          </div>

          <div className="relative">
            <Lock
              size={16}
              className="absolute left-4 top-1/2 -translate-y-1/2 text-gray-500"
            />
            <input
              type={showPassword ? 'text' : 'password'}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Password (min. 8 chars)"
              className="glass-input w-full rounded-2xl pl-11 pr-12 py-3.5 text-white placeholder-gray-500"
              required
              minLength={8}
            />
            <button
              type="button"
              onClick={() => setShowPassword(!showPassword)}
              className="absolute right-4 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-300 transition-colors cursor-pointer"
            >
              {showPassword ? <EyeOff size={16} /> : <Eye size={16} />}
            </button>
          </div>

          <AnimatedButton
            type="submit"
            fullWidth
            disabled={loading}
            className="mt-2"
          >
            {loading ? (
              <motion.span
                animate={{ rotate: 360 }}
                transition={{ repeat: Infinity, duration: 1, ease: 'linear' }}
                className="inline-block w-5 h-5 border-2 border-white/30 border-t-white rounded-full"
              />
            ) : (
              <span className="flex items-center justify-center gap-2">
                {isLogin ? 'Login' : 'Create Account'}
                <ArrowRight size={18} />
              </span>
            )}
          </AnimatedButton>
        </form>

        {/* Footer */}
        <p className="text-center text-gray-500 text-xs mt-6">
          Built by Gagandeep Singh Rathore · SRM IST
        </p>
      </motion.div>
    </div>
  );
};

export default Login;
