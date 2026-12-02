import './styles/AnswerCard.css';
import { dateUtils } from '../utils/dateUtils';
import { useAuth } from '../context/AuthContext';
import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import filled_heart from '../assets/filled_heart.png';
import { Link } from "react-router-dom";
import heart from '../assets/heart.png';
import star from '../assets/star.png';
import filled_star from '../assets/filled_star.png';
import toast from 'react-hot-toast';

const AnswerCard = ({ answer, question, onDelete, onEdit, onVote, onCorrect }) => {

    const { user, isLoggedIn } = useAuth();
    const [isLiked, setIsLiked] = useState(answer.is_liked);
    const [rating, setRating] = useState(answer.rating);
    const isAnswerOwner = user && user.id === answer.owner_id;
    const isQuestionOwner = user && user.id === question.owner_id
    const [isCorrect, setIsCorrect] = useState(answer.is_correct);
    const navigate = useNavigate();

    useEffect(() => {
        setIsLiked(answer.is_liked);
        setRating(answer.rating);
    }, [answer.is_liked, answer.rating]);

    useEffect(() => {
        setIsCorrect(answer.is_correct);
    }, [answer.is_correct]);

    const toggleVote = () => {
        if (!isLoggedIn) {
            navigate('/auth/login');
            toast("Щоб проголосувати увійдіть у свій акаунт або зареєструйтесь!");
        }
        try {
            const voteValue = isLiked ? -1 : 1;
            setIsLiked(!isLiked);
            setRating(prevRating => isLiked ? prevRating - 1 : prevRating + 1);
            onVote(answer.question_id, answer.id, voteValue);
        } catch (err) {
            toast.error("Помилка голосування");
            setIsLiked(isLiked);
            setRating(rating);
        }
    }
    
    const handleCorrectClick = async () => {
        await onCorrect(question.id, answer.id, isCorrect);
        setIsCorrect(!isCorrect);
    }

    return (
        <div className={`answer-card ${isCorrect ? 'correct-answer' : ''}`}>
            <div className="metrics">
                <span className="rating-value">{rating || 0}</span>
                <span className="rating-label">голосів</span>
                <div className='mark-correct'>
                    {user && isQuestionOwner ? 
                        (<img
                            src={isCorrect ? filled_star : star}
                            className='correct-btn active'
                            onClick={handleCorrectClick}
                            title={isCorrect ? "Скасувати відмітку" : "Позначити як правильну"}
                        />) : isCorrect ? (
                            <img src={filled_star} className="correct-badge" title="Автор вибрав цю відповідь" />
                            ) : null
                    }
                </div>
            </div>

            <div className="main-content">
                <div className="answer-header">
                    <span className="answer-author"> <Link to={`/users/${answer.owner_id}`}>{answer.owner_username}</Link></span>
                    <span className="answer-date">{dateUtils(answer.created_at)}</span>
                </div>

                <div className="answer-content">
                    <p>{answer.content}</p>
                </div>

                <div className="question-actions">

                    <div className={`voting-block ${isLiked ? 'liked' : ''}`} onClick={toggleVote}>
                        <img src={isLiked ? filled_heart : heart} alt="heart" />
                        <span className="rating-value">{rating}</span>
                    </div>

                    {isAnswerOwner && (
                        <div className="author-controls">
                            <button className="edit-btn" onClick={() => onEdit(answer.question_id, answer.id)}>
                                Редагувати
                            </button>
                            <button className="delete-btn" onClick={() => onDelete(answer.question_id, answer.id)}>
                                Видалити
                            </button>
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
};

export default AnswerCard;