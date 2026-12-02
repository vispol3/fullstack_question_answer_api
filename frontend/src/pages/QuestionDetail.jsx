import { useParams, useRevalidator } from "react-router-dom";
import api from "../api/api";
import { useState, useEffect } from "react";
import AnswerCard from '../components/AnswerCard';
import AnswerEdit from "./AnswerEdit";
import './styles/QuestionDetail.css';
import { useAuth } from '../context/AuthContext';
import { useNavigate } from "react-router-dom";
import { dateUtils } from "../utils/dateUtils";
import filled_heart from '../assets/filled_heart.png';
import heart from '../assets/heart.png';
import toast from 'react-hot-toast';

const QuestionDetail = () => {
    const { user, isLoggedIn } = useAuth();
    const navigate = useNavigate();
    const {questionId} = useParams();
    const [question, setQuestion] = useState(null);
    const [answers, setAnswers] = useState([]);
    const [answerData, setAnswerData] = useState({content: ''});
    const [total, setTotal] = useState(0);
    const [answerParams, setAnswerParams] = useState({
        limit: 5,
        offset: 0,
        sort: "newest",
    });
    const [isLiked, setIsLiked] = useState(false);
    const [rating, setRating] = useState(0);

    const isOwner = question && user && user.id === question.owner_id;

    const fetchQuestion = async () => {
        try {
            const response = await api.get(`questions/${questionId}`);
            setQuestion(response.data);
            setIsLiked(response.data.is_liked);
            setRating(response.data.rating)

        } catch (err) {
            setError(err);
        }
    };

    useEffect(() => {
        fetchQuestion();
    }, [questionId]);

    const fetchAnswers = async () => {
        try {
            const response = await api.get(`questions/${questionId}/answers`, { params: answerParams });
            setAnswers(response.data.items);
            setTotal(response.data.total);
        } catch (err) {
            toast.error("Помилка завантаження відповідей");
        }
    }

    useEffect(() => {
        fetchAnswers();
    }, [answerParams, questionId]);

    const handleDeleteClick = async () => {
        const isConfirmed = window.confirm("Ви впевнені, що хочете видалити це запитання?");
        if (!isConfirmed) return;

        try {
            await api.delete(`/questions/${questionId}`);
            toast.success("Питання успішно видалено");
            navigate("/questions");
        } catch (err) {
            toast.error("Помилка видалення")
        }
    };

    const handleAddAnswer = async (e) => {
        e.preventDefault();
        try {
            const response = await api.post(`/questions/${questionId}/answer`, answerData);
            toast.success("Відповідь додана успішно");
            const newAnswer = response.data;
            setAnswers((prevAnswers) => [newAnswer, ...prevAnswers]);
            setTotal((prevTotal) => prevTotal + 1);
            setAnswerData({content: ''});
        } catch (err) {
            toast.error("Помилка додавання відповіді!")
        }
    }

    const handleDeleteAnswer = async (questionId, answerId) => {
        const isConfirmed = window.confirm("Ви впевнені, що хочете видалити цю відповідь?")

        if (!isConfirmed) return;

        try {
            await api.delete(`/questions/${questionId}/answers/${answerId}`);
            setAnswers(prev => prev.filter(ans => ans.id !== answerId));
            setTotal(prev => prev - 1);
            toast.success("Відповідь видалена успішно");
        } catch (err) {
            toast.error('Помилка видалення питання');
        }
    }

    const handleEditAnswerClick = (questionId, answerId) => {
        try {
            navigate(`/questions/${questionId}/answers/${answerId}/edit`)
        } catch (err) {
            alert('Помилка навігації на сторінку редагування.')
        }
    }

    const handleAnswerVote = async (questionId, answerId, value) => {
        return await api.post(`/questions/${questionId}/answers/${answerId}/vote`, { value });
    }

    const toggleVote = async () => {
        if (isLoggedIn) {
            try {
                const voteValue = isLiked ? -1 : 1
                setIsLiked(!isLiked);
                setRating(prevRating => isLiked ? prevRating - 1 : prevRating + 1);
                await api.post(`/questions/${questionId}/vote`, { value: voteValue });
                toast(isLiked ? 'Ви прибрали свій голос.' : 'Ви вподобали питання.')
            } catch (err) {
                toast.error("Помилка голосування");
                setIsLiked(isLiked);
                setRating(rating);
            }
        } else {
            toast("Щоб проголосувати увійдіть у свій акаунт або зареєструйтесь!");
            navigate('/auth/login')
        }
    }

    const handleCorrectClick = async (questionId, answerId, value) => {
        try {
            const newValue = !value;
            await api.post(`/questions/${questionId}/answers/${answerId}/correct?value=${newValue}`);
            toast.success(newValue ? "Відповідь прийнята!" : "Статус скасовано");
            fetchAnswers();
        } catch (err) {
            toast.error("Неможливо відзначити цю відповідь")
        }
    }

    const handleSort = (e) => {
        setAnswerParams({ ...answerParams, sort: e.target.value });
    }

    if (!question) {
        return <div>Завантаження...</div>
    } 

    return (
        <div className="question-detail-container">
            <header className="question-header">
                <span>{question.title}</span>
                <div className="question-meta">
                    <span>Автор: <strong>{question.owner_username}</strong></span>
                    <span>Опубліковано: <strong>{dateUtils(question.created_at)}</strong></span>
                </div>
            </header>

            <article className="question-body">
                <div className="question-content">
                    <p>{question.content}</p>
                </div>
            </article>

            <div className="owner-actions">
                {isOwner && (
                    <div className="actions-container">
                        <button className="edit-btn" onClick={() => navigate(`/questions/${question.id}/edit`)}>Редагувати</button>
                        <button className="delete-btn" onClick={handleDeleteClick}>Видалити</button>
                    </div>
                )}
            </div>

            <div className={`voting-zone ${isLiked ? 'liked' : ''}`}onClick={toggleVote}>
                <img src={isLiked ? filled_heart : heart} alt="heart" />
                <span>{rating}</span>
            </div>

            <hr className="divider" />
            
            <div className="answers-section">
                <div className="answers-header-container">
                    <h3> Відповіді ({total}) </h3>
                    <div className="sort-wrapper">
                        <label htmlFor="sort">Сортувати:</label>
                        <select id="sort" className="select-answ-sort" onChange={handleSort}>
                            <option value={"newest"}>Найновіші</option>
                            <option value={"votes"}>Найпопулярніші</option>
                        </select>
                    </div>
                </div>
                {answers && answers.length > 0 ? (
                    answers.map((answer) => (
                        <AnswerCard
                            key={answer.id}
                            answer={answer}
                            question={question}
                            onDelete={handleDeleteAnswer}
                            onEdit={handleEditAnswerClick}
                            onVote={handleAnswerVote}
                            onCorrect={handleCorrectClick}
                        />
                    ))
                ) : (<p className="no-answers">Відповідей поки немає.</p>)}
                
                {user && isLoggedIn ? (<div className="add-answer-container">
                    <h3>Ваша відповідь: </h3>
                    <form className="add-answer-form" onSubmit={handleAddAnswer}>
                        <textarea
                            id="answer"
                            placeholder="Напишіть свою відповідь..."
                            value={answerData.content}
                            onChange={(e) => setAnswerData({ ...answerData, content: e.target.value })}
                            rows="10"
                        />
                        <button type="submit" className="save-btn">Опублікувати відповідь</button>
                    </form>
                    
                </div>) : (
                        <p className="auth-prompt">Зареєструйтесь, щоб додати відповідь.</p>
                )
                }
            </div>
        </div>
    )
};

export default QuestionDetail;