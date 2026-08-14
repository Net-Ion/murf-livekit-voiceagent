'use client';

import React, { useEffect, useState } from 'react';
import { useTheme } from 'next-themes';
import { Sun, Moon } from 'lucide-react';
import { cn } from '@/lib/shadcn/utils';

interface ThemeToggleProps {
  className?: string;
  showLabel?: boolean;
}

export function ThemeToggle({ className, showLabel = false }: ThemeToggleProps) {
  const { theme, setTheme, resolvedTheme } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  if (!mounted) {
    return (
      <div
        className={cn(
          'size-9 rounded-full bg-slate-200/50 dark:bg-slate-800/50 border border-slate-300/30 dark:border-blue-500/20 animate-pulse',
          className
        )}
      />
    );
  }

  const isDark = resolvedTheme === 'dark' || theme === 'dark';

  return (
    <button
      type="button"
      onClick={() => setTheme(isDark ? 'light' : 'dark')}
      aria-label="Toggle dark and light theme"
      title={isDark ? 'Switch to Light Mode' : 'Switch to Dark Mode'}
      className={cn(
        'relative inline-flex items-center justify-center gap-2 rounded-full px-3 py-1.5 text-xs font-bold transition-all duration-300 cursor-pointer shadow-xs hover:scale-105 active:scale-95 border',
        isDark
          ? 'bg-blue-950/60 hover:bg-blue-900/80 border-blue-500/30 text-cyan-300 shadow-blue-500/10'
          : 'bg-white hover:bg-blue-50/80 border-blue-200/80 text-blue-700 shadow-slate-200/50',
        className
      )}
    >
      {isDark ? (
        <Sun className="size-4 text-amber-300 transition-transform" />
      ) : (
        <Moon className="size-4 text-blue-600 transition-transform" />
      )}
      {showLabel && (
        <span className="font-semibold text-xs tracking-wide">
          {isDark ? 'Light' : 'Dark'}
        </span>
      )}
    </button>
  );
}
