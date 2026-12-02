import api from "../api/api";
import { Link } from "react-router-dom";
import './styles/QuestionCard.css'

const QuestionCard = (props) => {

    return (
        <div key={props.question.id} className='question-card'>
            <div className="metrics">
                <span className="rating-value">{props.question.rating}</span>
                <span className="rating-label">голосів</span>
            </div>
            <div className="main-content">
                <Link className="question-title" to={`/questions/${props.question.id}`}>{props.question.title}</Link>
                <p className="author-info">Author: <Link to={`/users/${props.question.owner_id}` }><strong>{props.question.owner_username}</strong> </Link></p>
                <div className="tag-container">
                    {props.question.tags && props.question.tags.map((tag, index) => (
                        <div className={`tag-${index}`} key={tag.name}>
                            <Link to={`/questions?tag=${tag.name}`} className="tag-pill"> {tag.name} </Link>
                        </div>
                    ))}
                </div>
            </div>
        </div>
    )
};

export default QuestionCard;