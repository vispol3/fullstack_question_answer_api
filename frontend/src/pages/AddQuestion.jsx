import api from "../api/api";
import { useAuth } from "../context/AuthContext";
import { useState } from "react";
import { useNavigate } from "react-router-dom";
import './styles/AddQuestion.css'
import toast from 'react-hot-toast';


const AddQuestion = () => {
    const navigate = useNavigate();
    const [formData, setFormData] = useState({ title: '', content: '', tags: '' })
    const { user } = useAuth();
    
    const handleSave = async (e) => {
        e.preventDefault();
        try {
            const tagsArray = formData.tags
                .split(/[\s,]+/)
                .filter(t => t.trim() !== '');
            const response = await api.post('/questions', { ...formData, tags: tagsArray });
            toast.success("Питання успішно опубліковано!");
            navigate(`/questions/${response.data.id}`);
        } catch (err) {
            console.log(err);
            toast.error("Помилка у збереженні питання");
        }
    }

    return (
        <div className="ask-question-container">
            <form className="ask-question-form">
                <label htmlFor="title">Заголовок: </label>
                <input
                    id="title"
                    type="text"
                    placeholder="Наприклад: Як налаштувати асинхронні запити в SQLAlchemy?"
                    value={formData.title}
                    onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                    required
                />
                <label htmlFor="content">Опис питання: </label>
                <p className="form-help-text">Детально опишіть вашу проблему. Додайте деталі, що допоможуть іншим користувачам вирішити її.</p>
                <textarea
                    id="content"
                    value={formData.content}
                    placeholder="Опишіть, що ви намагалися зробити, що очікували отримати і яка помилка виникає..."
                    onChange={(e) => setFormData({ ...formData, content: e.target.value })}
                    rows="10"
                   
                />
                <label htmlFor="tags">Теги (через пробіл): </label>
                <p className="form-help-text">Додайте декілька тегів, які найкраще описують тему вашого запитання.</p>
                <input
                    id="tags"
                    type="text"
                    placeholder="Наприклад: fastapi python sqlalchemy"
                    value={formData.tags}
                    onChange={(e) => setFormData({ ...formData, tags: e.target.value })}
                />
                <div className="form-actions">
                    <button type="submit" onClick={handleSave} className="save-btn">Опублікувати запитання</button>
                    <button type="button" onClick={()=>navigate(-1)} className="cancel-btn">Скасувати</button>
                </div>
            </form>
        </div>
    )
};

export default AddQuestion;