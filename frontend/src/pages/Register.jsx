import api from "../api/api";
import { useContext, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import './styles/Register.css'
import toast from 'react-hot-toast';

const Register = () => {
    const [formData, setFormData] = useState({username: '', password: '', bio: ''})
    const [error, setError] = useState(null);
    const navigate = useNavigate();

    const { register } = useAuth();

    const handleSubmit = async (e) => {
        e.preventDefault();
        setError('');
        try {
            await register(formData);
            toast.success("Успішна реєстрація! Тепер увійдіть в свій акаунт.");
            navigate('/auth/login');
        } catch (err) {
            if (err.response && err.response.status === 400) {
                setError('Користувач з таким іменем вже існує!')
            } else {
                setError('Помилка серверу!')
            }
        }
    }

    return (
        <div className="register-container">
            <h1>Реєстрація</h1>
            {error &&
                <div className="register-error" style={{color: 'red', marginBottom: '10px'}}>
                    <p>{error}</p>
                </div>
            }
            <form onSubmit={handleSubmit}>
                <div className="form-group">
                    <label htmlFor="username">Ім'я користувача: </label>
                    <input id="username" className="input-field" type="text" placeholder="Username..." onChange={(e) => setFormData({...formData, username: e.target.value})}  required/>
                </div>

                <div className="form-group">
                    <label htmlFor="password">Пароль: </label>
                    <input id="password" className="input-field" type="password" placeholder="Password..." onChange={(e) => setFormData({ ...formData, password: e.target.value })} required />
                </div>

                <div className="form-group">
                    <label htmlFor="bio">Напишіть щось про себе: </label>
                    <textarea id="bio" className="textarea-field" placeholder="Bio..." onChange={(e) => setFormData({ ...formData, bio: e.target.value })}/>
                </div>
                <button type="submit" className="submit-btn">Зареєструватись</button>
            </form>
        </div>
    )
    
};

export default Register;