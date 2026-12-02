import './styles/SearchBar.css'

const SearchBar = ({ searchInput, setSearchInput, onSearch, className }) => {
    return (

        <div className={`search-bar-wrapper ${className}`}>
            <input
                type="text"
                placeholder="Пошук..."
                value={searchInput}
                onChange={(e) => setSearchInput(e.target.value)}
            />
            <button type="submit" onClick={onSearch}>Шукати</button>
        </div>
    )
};

export default SearchBar;