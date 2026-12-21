import { Route, Routes } from 'react-router-dom'
import MainLayout from './layouts/MainLayout'
import Home from './pages/Home'
import Chat from './pages/Chat'
import Explorer from './pages/Explorer'
import About from './pages/About'
export default function App() {
  return <Routes><Route element={<MainLayout />}><Route path="/" element={<Home />} /><Route path="/chat" element={<Chat />} /><Route path="/explorer" element={<Explorer />} /><Route path="/about" element={<About />} /></Route></Routes>
}
