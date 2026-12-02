import api from "../api/api";
import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import './styles/EditQuestion.css';
import toast from 'react-hot-toast';

const QuestionEdit = () => {
    const navigate = useNavigate();
    const { questionId } = useParams();
    const [isLoading, setIsLoading] = useState(true);
    const [formData, setFormData] = useState({title: '', content: '', tags: ''})

    const fetchQuestion = async () => {
        try {
            const response = await api.get(`/questions/${questionId}`);
            const tagsString = response.data.tags ? response.data.tags.map(t => t.name).join(' ') : '';
            setFormData({ title: response.data.title, content: response.data.content, tags: tagsString });            
            setIsLoading(false);
        } catch (err) {
            toast.error('Помилка фетчінгу даних.');
            navigate(-1);
        }
    }

    useEffect(() => {
        fetchQuestion();
    }, [questionId]);

    const handleSave = async (e) => {
        e.preventDefault();
        const tagsArray = formData.tags
            .split(/[\s,]+/)
            .filter(t => t.trim() !== '');
        try {
            const response = await api.patch(`/questions/${questionId}`, {...formData, tags: tagsArray});
            navigate(`/questions/${questionId}`);
        } catch (err) {
            toast.error("Помилка редагування питання.")
        }
    }

    if (isLoading) return <div>Завантаження...</div>;

    return (
        <div className="edit-question-container">
            <h1>Редагувати питання</h1>
            <form className="edit-form">
                <label>Заголовок питання: </label>
                <input
                    type="text"
                    value={formData.title}
                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                    required
                />
                <label>Опис проблеми: </label>
                <input
                    type="text"
                    value={formData.content}
                    onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                />
                <label>Теги: </label>
                
                <input
                    type="text"
                    value={formData.tags}
                    onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                />

                <div className="edit-actions">
                    <button onClick={handleSave} className="save-btn">Зберегти</button>
                    <button onClick={()=>navigate(-1)} className="cancel-btn">Скасувати</button>
                </div>
                
            </form>
        </div>
    )
};

export default QuestionEdit;