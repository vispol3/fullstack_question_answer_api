import './App.css'
import { BrowserRouter, Routes, Route, useNavigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';
import Login from './pages/Login'
import Home from './pages/Home'
import Register from './pages/Register'
import Questions from './pages/Questions';
import QuestionDetail from './pages/QuestionDetail';
import QuestionEdit from './pages/QuestionEdit';
import AnswerEdit from './pages/AnswerEdit';
import MyProfile from './pages/MyProfile';
import AddQuestion from './pages/AddQuestion';
import UserProfile from './pages/UserProfile';
import About from './pages/About';
import { useState } from 'react';
import Layout from './components/Layout';


function App() {

    const [searchInput, setSearchInput] = useState("");
    const [isLoggedIn, setIsLoggedIn] = useState(false);
    const navigate = useNavigate();

    const handleSearchClick = () => {
        if (searchInput.trim()) {
            navigate(`/questions?search=${encodeURIComponent(searchInput)}`);
            setSearchInput("");
        } else {
            navigate('/questions');
        }
    }

    return (
        <>
            <Toaster 
                position="top-center" 
                reverseOrder={false} 
                toastOptions={{
                    duration: 3000,
                    style: {
                        background: '#363636',
                        color: '#fff',
                    },
                }}
            />
            <Routes>
                <Route path="/" element={
                    <Layout
                        searchInput={searchInput}
                        setSearchInput={setSearchInput}
                        handleSearchClick={handleSearchClick}
                        isLoggedIn={isLoggedIn} />
                }>
                    <Route path='/about' element={<About />} />
                    <Route path='/auth/login' element={<Login />} />
                    <Route path='/auth/register' element={<Register />} />
                    <Route path='/questions' element={<Questions />} />
                    <Route path='/questions/:questionId' element={<QuestionDetail />} />
                    <Route path='/questions/:questionId/edit' element={<QuestionEdit />} />
                    <Route path='/questions/ask' element={<AddQuestion />} />
                    <Route path='/questions/:questionId/answers/:answerId/edit' element={<AnswerEdit />} />
                    <Route path='/users/me' element={<MyProfile />} />
                    <Route path='/users/:userId' element={ <UserProfile /> } />
                </Route>
            </Routes>
        </>
        
    );
}

export default App;
