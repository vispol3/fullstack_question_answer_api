import './styles/MyProfile.css';
import api from '../api/api';
import { useAuth } from '../context/AuthContext';
import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import toast from 'react-hot-toast';

const MyProfile = (props) => {
    const { user, setUser, logout } = useAuth();
    const [isEditing, setIsEditing] = useState(false);
    const [formData, setFormData] = useState({ username: '', bio: '' });
    const navigate = useNavigate();

    const [questions, setQuestions] = useState([]);

    const fetchMyQuestions = async () => {
        try {
            const response = await api.get("/questions/my");
            setQuestions(response.data)
        } catch (err) {
            toast.error("Не вдалося завантажити питання");
        }
    }

    useEffect(() => {
        if (user) {
            fetchMyQuestions();
        }
    }, [user]);

    useEffect(() => {
        if (user) {
           setFormData({ username: user.username, bio: user.bio || '' }); 
        }
        
    }, [user])

    const handleSave = async () => {
        try {
            const response = await api.patch('/users/me', formData);
            setUser(response.data);
            setIsEditing(false);
        } catch (err) {
            toast.error("Помилка при оновленні профілю.");
        }
    };

    const handleLogout = async () => {
        try {
            logout();
            toast.success('Ви вийшли з акаунту.');
            navigate("/auth/login");
        } catch (err) {
            toast.error("Помилка виходу із системи");
        }
    }

    if (!user) return <div>Завантаження...</div>;

    return (
        <div className="profile-container">
            <header className="profile-main-header">
                <h1>Мій профіль</h1>
            </header>
            <div className="profile-card">
                {isEditing ? (
                    <div className="profile-edit-form">
                        <div className='input-group'>
                            <label>Ім'я:</label>
                            <input
                                value={formData.username}
                                onChange={(e) => setFormData({ ...formData, username: e.target.value })}
                            />
                        </div>
                        <div className='input-group'>
                            <label>Про себе:</label>
                            <input
                                value={formData.bio}
                                onChange={(e) => setFormData({ ...formData, bio: e.target.value })}
                            />
                        </div>
                        <div className='button-group'>
                            <button onClick={handleSave} className="save-btn">Зберегти</button>
                            <button onClick={() => setIsEditing(false)} className="cancel-btn">Скасувати</button>
                        </div>
                    </div>

                ) : (
                    <div className="profile-view">
                            <div className="user-identity">
                                <div className="avatar-big">{user.username.charAt(0)}</div>
                                <div className="user-details">
                                    <h2>{user.username}</h2>
                                    <p className="user-bio">{user.bio || "Ви ще нічого не написали про себе..."}</p>
                                </div>
                            </div>
                            <div className='profile-actions'>
                                <button onClick={() => setIsEditing(true)} className='edit-btn' type='submit'>Редагувати</button>
                                <button onClick={handleLogout} className='logout-btn'>Вийти</button>
                            </div>
                    </div>
                )}
            </div>

            <div className="my-questions-list">
                <h3>Мої питання</h3>
                <div className="questions-grid">
                    {questions && questions.length > 0 ? (
                        questions.map(q => (
                            <div key={q.id} className="question-card-mini" onClick={() => navigate(`/questions/${q.id}`)}>
                                <h4>{q.title}</h4>
                                <div className="q-mini-footer">
                                    <span>Переглянути відповіді →</span>
                                </div>
                            </div>
                        ))
                    ) : (
                        <p className="no-data">Ви ще не поставили жодного питання.</p>
                    )}
                </div>
            </div>
        </div>
    )
};

export default MyProfile;