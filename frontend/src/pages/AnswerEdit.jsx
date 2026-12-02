import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import api from "../api/api";

const AnswerEdit = () => {
    const navigate = useNavigate();
    const { questionId, answerId } = useParams();
    const [isLoading, setIsLoading] = useState(true);
    const [formData, setFormData] = useState({ content: '' });

    const fatchAnswerData = async () => {
        try {
            const response = await api.get(`/questions/${questionId}/answers/${answerId}`)
            setFormData({ content: response.data.content });
            setIsLoading(false);
        } catch (err) {
            alert('Помилка фетчінгу даних.');
            navigate(-1);
        }
    }

    useEffect(() => {
        fatchAnswerData();
    }, [questionId, answerId]);

    const handleSave = async (e) => {
        e.preventDefault();
        try {
            await api.patch(`/questions/${questionId}/answers/${answerId}`, formData);
            alert("Відповідь додана успішно")
            navigate(`/questions/${questionId}`);
        } catch (err) {
            alert("Помилка редагування відповіді")
        }

    }

    const handleCancel = (e) => {
        e.preventDefault();
        navigate(-1);
    }

    if (isLoading) return <div>Завантаження...</div>;

    return (
        <div className="edit-question-container">
            <h1>Редагувати відповідь</h1>
            <form className="edit-form">
                <label htmlFor="content">Ваша відповідь: </label>
                <textarea
                    id="content"
                    value={formData.content}
                    onChange={(e)=>setFormData({...formData, content: e.target.value})}
                />
                <div className="edit-actions">
                    <button onClick={handleSave} type="submit" className="save-btn">Зберегти</button>
                    <button onClick={handleCancel} type="button" className="cancel-btn">Скасувати</button>
                </div>
            </form>
        </div>
    )

};

export default AnswerEdit;