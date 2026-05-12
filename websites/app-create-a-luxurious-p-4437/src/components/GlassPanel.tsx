"use client";
import React from "react";

interface GlassPanelProps {
  children: React.ReactNode;
  className?: string;
  hover?: boolean;
}

export default function GlassPanel({ children, className = "", hover = true }: GlassPanelProps) {
  return (
    <div className={`rounded-2xl backdrop-blur-xl bg-white/[0.06] border border-white/[0.08] p-6 ${hover ? "hover:bg-white/[0.1] hover:border-white/[0.12] transition-all duration-300" : ""} ${className}`}>
      {children}
    </div>
  );
}