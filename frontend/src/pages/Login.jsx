import { useState } from "react";
import api from "../api/api";
import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { useNavigate, useLocation } from "react-router-dom";
import toast from 'react-hot-toast';
import './styles/Login.css'

const Login = () => {
    const [formData, setFormData] = useState({username: '', password: ''});
    const { login } = useAuth();
    const [error, setError] = useState('');
    const navigate = useNavigate();
    const location = useLocation();

    const from = location.state?.from || '/questions';
    
    const handleSubmit = async (e) => {
        e.preventDefault();
        try {
            await login(formData.username, formData.password);
            toast.success('Успішний вхід');
            navigate(from, {replace: true});
        } catch (err) {
            if (err.response && err.response.status === 401) {
                setError("Неправильний логін або пароль! Можливо, ви ще не зареєстровані?");
            } else {
                setError("Помилка сервера!" + err.message);
            }
        }
    } 

    return (

        <div className="login-container">
            {error && (
                <div className="error-message">
                    <p>{error}</p>
                    {error.includes("зареєстровані") && <p>Перейти до <Link to='/auth/register'>реєстрації</Link>.</p>}
                </div>
            )}
            <h2>Вхід у систему</h2>
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="username">Ім'я користувача:</label>
                    <input className="input-field" id="username" type="text" placeholder="Username..." onChange={(e) => setFormData({ ...formData, username: e.target.value })} required />
                </div>

                <div className="form-group">
                    <label htmlFor="password">Пароль: </label>
                    <input className="input-field" id="password" type="password" placeholder="Password..." onChange={(e) => setFormData({ ...formData, password: e.target.value })} required />
                </div>
                <button className="submit-btn" type="submit">Увійти</button>
            </form>
        </div>
    )
}

export default Login;