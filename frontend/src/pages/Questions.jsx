import api from "../api/api";
import { useState, useEffect } from "react";
import QuestionCard from "../components/QuestionCard";
import { useSearchParams } from "react-router-dom";
import SearchBar from "../components/SearchBar";
import './styles/Questions.css';
import toast from 'react-hot-toast';

const Questions = () => {
    const [questions, setQuestions] = useState([]);
    const [total, setTotal] = useState(0);
    const [searchInput, setSearchInput] = useState('');
    const [searchParam] = useSearchParams();
    const tagFromUrl = searchParam.get("tag");
    const searchQuery = searchParam.get("search") || "";

    const [params, setParams] = useState({
        limit: 5,
        offset: 0,
        sort: "newest",
        search: "",
        tag: tagFromUrl || ""
    })

    useEffect(() => {
        setParams(prev => ({
            ...prev, tag: tagFromUrl || "", offset: 0
        }))
    }, [tagFromUrl])

    useEffect(() => {
        setParams(prev => ({
            ...prev, search: searchQuery || "", offset: 0
        }))
    }, [searchQuery]);

    const fetchQuestions = async () => {
        try {
            const response = await api.get("/questions", {params});
            setQuestions(response.data.items);
            setTotal(response.data.total);
        } catch (err) {
            toast.error('Помилка отримання питань: ' + err.message);
        }
    };

    useEffect(() => {
        fetchQuestions();
    }, [params]);

    const handleSearchClick = (e) => {
        setParams({...params, search: searchInput, offset: 0})
    }

    const handleSort = (sortValue) => {
        setParams({ ...params, sort: sortValue })
    }
    return (
        <div className="questions-container">
            <h1>Найактуальніші питання!</h1>
            <div className="controls-bar">
                <SearchBar
                    searchInput={searchInput}
                    setSearchInput={setSearchInput}
                    onSearch={handleSearchClick}
                    className="page-search"
                />
                <div className="sort-buttons-group">
                    <button
                        className={`sort-tab-btn ${params.sort === 'newest' ? 'active' : ''}`}
                        onClick={() => handleSort('newest')} 
                    >
                        Нові
                    </button>
                    <button
                        className={`sort-tab-btn ${params.sort === 'votes' ? 'active' : ''}`}
                        onClick={() => handleSort('votes')}
                    >
                        Популярні
                    </button>
                </div>
            </div>

            <div className="questions-list">
                {questions && questions.length>0 ? (questions.map(q => <QuestionCard key={q.id} question={q} />)) : (
                    <div className="no-questions">
                        <h1>За вашим запитом нічого не знайдено.</h1>
                    </div>
                )}
            </div>
            
            <div className="pagination-controls">
                <button
                    onClick={() => setParams({ ...params, offset: params.offset - params.limit })}
                    disabled={params.offset === 0}>
                    Назад
                </button>
                <button
                    onClick={() => setParams({ ...params, offset: params.offset + params.limit })}
                    disabled={params.offset + params.limit >= total}>
                    Вперед
                </button>
            </div>
            
        </div>
    )
};

export default Questions;