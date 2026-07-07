import { motion } from 'framer-motion';

/**
 * AnimatedButton — CTA with press / hover physics feedback.
 *
 * VISUAL HOW-IT-WORKS:
 * • whileHover scale 1.02                   → subtle "lift" on hover
 * • whileTap scale 0.95                     → spring press feedback
 * • btn-primary class gives gradient + glow → Rose gradient + shadow
 */
const AnimatedButton = ({
  children,
  onClick,
  className = '',
  type = 'button',
  disabled = false,
  variant = 'primary',
  fullWidth = false,
}) => {
  const baseClasses = variant === 'primary'
    ? 'bg-gradient-to-br from-cyber-pink to-cyber-pink-dark text-white font-bold px-6 py-3 rounded-2xl shadow-glow cursor-pointer transition-all hover:bg-gradient-to-tl hover:from-electric-indigo hover:to-cyber-pink'
    : 'glass border border-[rgba(255,255,255,0.1)] text-white font-semibold px-6 py-3 rounded-2xl cursor-pointer hover:bg-[rgba(255,255,255,0.1)] transition-all';

  return (
    <motion.button
      whileHover={{ scale: disabled ? 1 : 1.02 }}
      whileTap={{ scale: disabled ? 1 : 0.95 }}
      transition={{ type: 'spring', stiffness: 400, damping: 17 }}
      type={type}
      onClick={onClick}
      disabled={disabled}
      className={`${baseClasses} ${fullWidth ? 'w-full' : ''} ${
        disabled ? 'opacity-50 cursor-not-allowed' : ''
      } ${className}`}
    >
      {children}
    </motion.button>
  );
};

export default AnimatedButton;
