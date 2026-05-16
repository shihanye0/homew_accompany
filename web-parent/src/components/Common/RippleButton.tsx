/**
 * RippleButton Component
 * 带波纹效果的按钮组件
 */

import React, { useState, useRef } from 'react';
import { Button } from 'antd';
import type { ButtonProps } from 'antd';
import { motion, AnimatePresence } from 'framer-motion';

interface RippleButtonProps extends ButtonProps {
  children: React.ReactNode;
}

interface Ripple {
  x: number;
  y: number;
  size: number;
  id: number;
}

const RippleButton: React.FC<RippleButtonProps> = ({ children, onClick, ...props }) => {
  const [ripples, setRipples] = useState<Ripple[]>([]);
  const buttonRef = useRef<HTMLDivElement>(null);
  const rippleIdRef = useRef(0);

  const handleClick = (e: React.MouseEvent<HTMLElement>) => {
    if (!buttonRef.current) return;

    const rect = buttonRef.current.getBoundingClientRect();
    const x = e.clientX - rect.left;
    const y = e.clientY - rect.top;
    const size = Math.max(rect.width, rect.height) * 2;

    const newRipple: Ripple = {
      x,
      y,
      size,
      id: rippleIdRef.current++,
    };

    setRipples((prev) => [...prev, newRipple]);

    // Remove ripple after animation completes
    setTimeout(() => {
      setRipples((prev) => prev.filter((r) => r.id !== newRipple.id));
    }, 600);

    // Call original onClick handler
    if (onClick) {
      onClick(e);
    }
  };

  return (
    <div ref={buttonRef} style={{ position: 'relative', display: 'inline-block' }}>
      <Button {...props} onClick={handleClick}>
        {children}
      </Button>
      <AnimatePresence>
        {ripples.map((ripple) => (
          <motion.span
            key={ripple.id}
            initial={{
              width: 0,
              height: 0,
              opacity: 0.5,
              x: ripple.x,
              y: ripple.y,
            }}
            animate={{
              width: ripple.size,
              height: ripple.size,
              opacity: 0,
              x: ripple.x - ripple.size / 2,
              y: ripple.y - ripple.size / 2,
            }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.6, ease: 'easeOut' }}
            style={{
              position: 'absolute',
              borderRadius: '50%',
              backgroundColor: 'currentColor',
              pointerEvents: 'none',
              top: 0,
              left: 0,
            }}
          />
        ))}
      </AnimatePresence>
    </div>
  );
};

export default RippleButton;
