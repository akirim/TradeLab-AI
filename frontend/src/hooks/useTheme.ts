import { useEffect } from 'react';
import { useThemeStore } from '@/stores/themeStore';

/**
 * Hook for theme management
 */
export const useTheme = () => {
  const { theme, setTheme, getEffectiveTheme } = useThemeStore();

  useEffect(() => {
    // Apply theme on mount and when it changes
    const root = document.documentElement;
    const effectiveTheme = getEffectiveTheme();
    
    root.classList.remove('light', 'dark');
    root.classList.add(effectiveTheme);

    // Listen for system theme changes if theme is 'system'
    if (theme === 'system') {
      const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)');
      const handleChange = () => {
        const newTheme = mediaQuery.matches ? 'dark' : 'light';
        root.classList.remove('light', 'dark');
        root.classList.add(newTheme);
      };

      mediaQuery.addEventListener('change', handleChange);
      return () => mediaQuery.removeEventListener('change', handleChange);
    }
  }, [theme, getEffectiveTheme]);

  return {
    theme,
    setTheme,
    effectiveTheme: getEffectiveTheme(),
  };
};

