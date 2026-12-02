import './styles/About.css'

const About = ({ }) => {
    const techStack = [
        { name: 'FastAPI', type: 'Backend', desc: 'Асинхронний Python фреймворк з автоматичною валідацією даних.' },
        { name: 'React', type: 'Frontend', desc: 'Бібліотека для створення швидкого та інтерактивного інтерфейсу.' },
        { name: 'PostgreSQL', type: 'Database', desc: 'Надійна реляційна база даних для зберігання постів та профілів.' },
        { name: 'SQLAlchemy & Alembic', type: 'ORM & Migrations', desc: 'Інструменти для зручної роботи з БД та контролю версій схем.' },
        { name: 'Docker', type: 'DevOps', desc: 'Контейнеризація для легкого розгортання фронтенду та бекенду.' },
    ];
    return (
        <div className="about-container">
            <section className="about-hero">
                <h1>Q&A App</h1>
                <p className="hero-subtitle">
                    Це повнофункціональна вебплатформа для обміну знаннями серед користувачів.
                </p>
            </section>

            <section className="about-features">
                <h2>Що реалізовано в додатку?</h2>
                <div className="features-grid">
                    <div className="feature-item">
                        <span className="feature-icon">❓</span>
                        <h3>Запитання та теги</h3>
                        <p>Користувачі можуть публікувати питання, редагувати їх, видаляти та шукати за ключовими словами.</p>
                    </div>
                    <div className="feature-item">
                        <span className="feature-icon">💬</span>
                        <h3>Голосування та відповіді</h3>
                        <p>Можливість залишати коментарі, оцінювати корисність та обирати правильну відповідь зірочкою.</p>
                    </div>
                    <div className="feature-item">
                        <span className="feature-icon">👤</span>
                        <h3>Профілі користувачів</h3>
                        <p>Кожен розробник має свій публічний профіль, біографію та історію особистих запитань.</p>
                    </div>
                </div>
            </section>

            <section className="about-tech">
                <h2>Технологічний стек</h2>
                <div className="tech-list">
                    {techStack.map((tech, index) => (
                        <div key={index} className="tech-card">
                            <div className="tech-header">
                                <span className="tech-name">{tech.name}</span>
                                <span className="tech-badge">{tech.type}</span>
                            </div>
                            <p className="tech-desc">{tech.desc}</p>
                        </div>
                    ))}
                </div>
            </section>
        </div>
    )
}

export default About;