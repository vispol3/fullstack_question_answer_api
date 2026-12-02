import { Link } from "react-router-dom";
import SearchBar from "./SearchBar";
import { useSearchParams, useNavigate } from "react-router-dom";
import { useState } from "react";
import './styles/Header.css'
import { useAuth } from "../context/AuthContext";
import toast from 'react-hot-toast';

const Header = ({ searchInput, setSearchInput, handleSearchClick }) => {

    const { user, isLoggedIn, logout } = useAuth();
    const navigate = useNavigate();

    const handleAskQuestion = () => {
        if (isLoggedIn && user) {
            navigate('/questions/ask');
        } else {
            toast("Щоб поставити запитання увійдіть у свій акаунт або зареєструйтесь!")
            navigate('/auth/login', { state: { from: '/questions/ask' } });
        }
    };

    return (
        <header className="main-header">
            <div className="logo-section">
                <Link to="/questions">Q&A App</Link>
            </div>

            <nav className="nav-links">
                <Link to="/about">Про додаток</Link>
                <Link to="/questions">Стрічка</Link>
            </nav>

            <div className="header-search">
                <SearchBar
                    searchInput={searchInput}
                    setSearchInput={setSearchInput}
                    onSearch={handleSearchClick}
                    className="header-search"
                />
            </div>

            <div className="header-ask-question">
                <button className="ask-question-btn" onClick={handleAskQuestion}><strong>+ </strong>Поставити запитання</button>
            </div>

            <div className="auth-section">
                {isLoggedIn && user ? (
                    <Link to='/users/me' className="profile-link">Мій профіль</Link>
                ) : (
                        <>
                            <Link to='/auth/login'>Вхід</Link>
                            <Link to='/auth/register'>Реєстрація</Link>
                        </>    
                )}
            </div>
        </header>
    )
};

export default Header;