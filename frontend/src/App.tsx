import { Routes, Route } from 'react-router-dom';
import { useTheme } from '@/hooks/useTheme';
import { Header } from '@/components/layout/Header';
import { Footer } from '@/components/layout/Footer';
import TrainingPage from '@/pages/TrainingPage';

function App() {
  useTheme(); // Initialize theme

  return (
    <div className="min-h-screen flex flex-col bg-slate-50 dark:bg-slate-900">
      <Header />
      <main className="flex-1 container mx-auto px-4 sm:px-6 lg:px-8 py-8">
        <Routes>
          <Route path="/" element={<TrainingPage />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}

export default App;

