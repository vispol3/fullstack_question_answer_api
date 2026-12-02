import Header from "./Header";
import { Outlet } from "react-router-dom";

const Layout = ({ searchInput, setSearchInput, handleSearchClick, isLoggedIn }) => {
    return (
        <div className="app-layout">
            <Header
                searchInput={searchInput}
                setSearchInput={setSearchInput}
                handleSearchClick={handleSearchClick}
                isLoggedIn={isLoggedIn}
            />

            <main className="content">
                <Outlet />
            </main>
        </div>
    )
};

export default Layout;