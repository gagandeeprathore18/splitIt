import { motion, useMotionValue, useSpring, useTransform } from 'framer-motion';

/**
 * GlassCard — Premium Cyber Aurora 3D tilt component.
 *
 * VISUAL HOW-IT-WORKS:
 * • 3D Mouse tracking uses useMotionValue and transform
 * • translateZ pulls the content outwards to create a holographic effect
 * • Spring physics smooth out the mouse follow
 */
const GlassCard = ({ children, className = '', delay = 0, ...props }) => {
  const x = useMotionValue(0);
  const y = useMotionValue(0);

  const mouseXSpring = useSpring(x, { stiffness: 300, damping: 20 });
  const mouseYSpring = useSpring(y, { stiffness: 300, damping: 20 });

  const rotateX = useTransform(mouseYSpring, [-0.5, 0.5], ['7deg', '-7deg']);
  const rotateY = useTransform(mouseXSpring, [-0.5, 0.5], ['-7deg', '7deg']);

  const handleMouseMove = (e) => {
    const rect = e.currentTarget.getBoundingClientRect();
    const width = rect.width;
    const height = rect.height;
    const mouseX = e.clientX - rect.left;
    const mouseY = e.clientY - rect.top;
    x.set(mouseX / width - 0.5);
    y.set(mouseY / height - 0.5);
  };

  const handleMouseLeave = () => {
    x.set(0);
    y.set(0);
  };

  return (
    <motion.div
      onMouseMove={handleMouseMove}
      onMouseLeave={handleMouseLeave}
      initial={{ opacity: 0, y: 30 }}
      animate={{ opacity: 1, y: 0 }}
      style={{ rotateX, rotateY, transformStyle: 'preserve-3d' }}
      transition={{
        type: 'spring',
        stiffness: 260,
        damping: 20,
        delay,
      }}
      className={`glass rounded-4xl p-6 relative ${className}`}
      {...props}
    >
      {/* Container for parallax effect */}
      <div 
        style={{ transform: 'translateZ(40px)', transformStyle: 'preserve-3d' }} 
        className="w-full h-full relative z-10"
      >
        {children}
      </div>
    </motion.div>
  );
};

export default GlassCard;
