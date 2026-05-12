"use client";
import React, { useEffect, useState } from "react";
import { motion, useMotionValue, useSpring } from "framer-motion";

export default function CursorHalo() {
  const cursorX = useMotionValue(-100);
  const cursorY = useMotionValue(-100);
  const springConfig = { damping: 25, stiffness: 120 };
  const smoothX = useSpring(cursorX, springConfig);
  const smoothY = useSpring(cursorY, springConfig);
  const [visible, setVisible] = useState(false);

  useEffect(() => {
    const handleMouseMove = (e: MouseEvent) => {
      cursorX.set(e.clientX);
      cursorY.set(e.clientY);
      if (!visible) setVisible(true);
    };
    window.addEventListener("mousemove", handleMouseMove);
    return () => window.removeEventListener("mousemove", handleMouseMove);
  }, [cursorX, cursorY, visible]);

  if (!visible) return null;

  return (
    <motion.div
      className="pointer-events-none fixed inset-0 z-[9998]"
      aria-hidden="true"
    >
      <motion.div
        className="absolute w-[350px] h-[350px] rounded-full bg-accent/5 blur-[100px] mix-blend-screen"
        style={{ left: smoothX, top: smoothY, x: "-50%", y: "-50%" }}
      />
      <motion.div
        className="absolute w-[120px] h-[120px] rounded-full bg-white/5 blur-[40px] mix-blend-overlay"
        style={{ left: smoothX, top: smoothY, x: "-50%", y: "-50%" }}
      />
    </motion.div>
  );
}