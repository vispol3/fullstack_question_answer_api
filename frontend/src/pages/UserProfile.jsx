import api from "../api/api";
import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import toast from 'react-hot-toast';
import { dateUtils } from "../utils/dateUtils";
import QuestionCard from "../components/QuestionCard";
import './styles/UserProfile.css';

const UserProfile = () => {
    const { userId } = useParams();
    const [user, setUser] = useState(null);
    const [questions, setQuestions] = useState([]);
    const [isLoading, setIsLoading] = useState(true);

    const fetchUserDetail = async () => {
        try {
            const uResponse = await api.get(`/users/${userId}`);
            setUser(uResponse.data)
            const qResponse = await api.get(`/questions/user/${userId}`);
            setQuestions(qResponse.data)
            setIsLoading(false);
        } catch (err) {
            toast.error('Помилка відображення профілю користувача.');
        }
    }

    useEffect(() => {
        fetchUserDetail()
    }, []);

    if (isLoading) return <div>Завантаження...</div>

    return (
        <div className="user-profile-container">
            <div className="profile-info">
                <h1>Профіль користувача: {user.username}</h1>
                <div className="bio-section">
                    <strong>Про себе: </strong>
                    <span className="bio-text">
                        {user.bio && user.bio.length > 0
                            ? user.bio
                            : "Користувач ще нічого не написав про себе"}
                    </span>
                </div>
            </div>
            <section className="user-questions-section">
                <h2>Питання від користувача</h2>
                <div className="questions-list">
                    {questions && questions?.length > 0 ? (
                    questions.map(q => (
                        <QuestionCard key={q.id} question={q}  />
                    ))
                ) : (
                            <p className="no-questions-msg">Користувач ще не ставив питань.</p>
                )}
                </div>
            </section>
        </div>
    )
};

export default UserProfile;