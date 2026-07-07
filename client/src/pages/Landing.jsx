import { motion } from 'framer-motion';
import { Link } from 'react-router-dom';
import { ArrowRight, Receipt, Users, ShieldCheck, Wallet } from 'lucide-react';
import AnimatedButton from '../components/AnimatedButton';
import GlassCard from '../components/GlassCard';
import useAuth from '../hooks/useAuth';

/**
 * Landing Page — Public marketing page showcasing the app's value proposition.
 *
 * VISUAL HOW-IT-WORKS:
 * • Floating orbs for background depth
 * • Hero section with large typography and gradient text
 * • Features grid using GlassCards
 * • Clear call to action (varies based on auth state)
 */
const Landing = () => {
  const { user } = useAuth();

  return (
    <div className="min-h-screen relative overflow-hidden flex flex-col">
      {/* Background Orbs Removed - Handled by Aurora CSS */}

      {/* Navbar Minimal */}
      <nav className="glass-strong px-6 py-4 sticky top-0 z-50">
        <div className="max-w-6xl mx-auto flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-br from-cyber-pink to-cyber-pink-dark flex items-center justify-center shadow-glow">
              <Wallet size={20} className="text-white" />
            </div>
            <h1 className="font-display font-extrabold text-2xl tracking-tight text-white cursor-pointer">
              Split<span className="text-gradient">It</span>
            </h1>
          </div>

        </div>
      </nav>

      {/* Hero Section */}
      <main className="flex-1 flex flex-col items-center justify-center px-4 sm:px-6 relative z-10 pt-16 pb-24 text-center">
        <motion.div
          initial="hidden"
          animate="visible"
          variants={{
            hidden: { opacity: 0, y: 40 },
            visible: { opacity: 1, y: 0, transition: { staggerChildren: 0.15, delayChildren: 0.2, type: 'spring' } }
          }}
          className="max-w-3xl mx-auto"
        >
          <motion.h1 
            variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0, transition: { type: 'spring' } } }}
            className="font-display font-black text-5xl sm:text-7xl tracking-tighter text-white mb-6 leading-tight"
          >
            Split expenses, <br className="hidden sm:block" />
            <span className="text-gradient drop-shadow-lg">not friendships.</span>
          </motion.h1>
          <motion.p 
            variants={{ hidden: { opacity: 0, y: 20 }, visible: { opacity: 1, y: 0 } }}
            className="text-gray-300 text-lg sm:text-xl mb-10 max-w-2xl mx-auto"
          >
            The premium, secure, and mathematically perfect way to track shared expenses, compute net balances, and settle up with your friends.
          </motion.p>
          
          <motion.div 
            variants={{ hidden: { opacity: 0, scale: 0.8 }, visible: { opacity: 1, scale: 1, transition: { type: 'spring' } } }}
            className="flex flex-col sm:flex-row items-center justify-center gap-4"
          >
            {user ? (
              <Link to="/dashboard" className="w-full sm:w-auto">
                <AnimatedButton fullWidth className="text-lg px-8 py-4">
                  <span className="flex items-center justify-center gap-2">
                    Enter Dashboard
                    <ArrowRight size={20} />
                  </span>
                </AnimatedButton>
              </Link>
            ) : (
              <>
                <Link to="/login" className="w-full sm:w-auto">
                  <AnimatedButton variant="glass" fullWidth className="text-lg px-8 py-4">
                    <span className="flex items-center justify-center gap-2">
                      Log In
                    </span>
                  </AnimatedButton>
                </Link>
                <Link to="/login?mode=signup" className="w-full sm:w-auto">
                  <AnimatedButton variant="primary" fullWidth className="text-lg px-8 py-4">
                    <span className="flex items-center justify-center gap-2">
                      Sign Up
                      <ArrowRight size={20} />
                    </span>
                  </AnimatedButton>
                </Link>
              </>
            )}
          </motion.div>
        </motion.div>

        {/* Features Grid */}
        <div className="max-w-6xl mx-auto grid grid-cols-1 md:grid-cols-3 gap-6 mt-24">
          <GlassCard delay={0.2} className="text-left flex flex-col items-start hover:bg-glass-hover">
            <div className="w-14 h-14 rounded-2xl bg-cyber-pink/20 flex items-center justify-center mb-6 shadow-glow">
              <Receipt size={28} className="text-cyber-pink" />
            </div>
            <h3 className="font-display font-bold text-xl text-white mb-2">Track Everything</h3>
            <p className="text-gray-300 text-sm leading-relaxed">
              Log shared dinners, rent, or road trips in seconds. Keep all your shared financial history in one beautiful place.
            </p>
          </GlassCard>

          <GlassCard delay={0.3} className="text-left flex flex-col items-start hover:bg-glass-hover">
            <div className="w-14 h-14 rounded-2xl bg-neon-mint/20 flex items-center justify-center mb-6 shadow-glow-mint">
              <Users size={28} className="text-neon-mint" />
            </div>
            <h3 className="font-display font-bold text-xl text-white mb-2">Smart Math Engine</h3>
            <p className="text-gray-300 text-sm leading-relaxed">
              SplitIt automatically calculates who owes whom and optimizes transactions to minimize the number of transfers.
            </p>
          </GlassCard>

          <GlassCard delay={0.4} className="text-left flex flex-col items-start hover:bg-glass-hover">
            <div className="w-14 h-14 rounded-2xl bg-electric-indigo/20 flex items-center justify-center mb-6 shadow-lg shadow-electric-indigo/20">
              <ShieldCheck size={28} className="text-electric-indigo-light" />
            </div>
            <h3 className="font-display font-bold text-xl text-white mb-2">Enterprise Security</h3>
            <p className="text-gray-300 text-sm leading-relaxed">
              Bcrypt password hashing, JWT guards, and strict ownership validation.
            </p>
          </GlassCard>
        </div>
      </main>

      {/* Footer
      <footer className="py-8 text-center text-gray-500 text-sm relative z-10 glass mt-auto">
        <p>Built with ❤️ by Gagandeep Singh Rathore</p>
      </footer> */}
    </div>
  );
};

export default Landing;
