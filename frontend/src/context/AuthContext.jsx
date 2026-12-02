import { createContext, useState, useContext, useEffect } from "react";
import api from "../api/api";

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
    const [user, setUser] = useState(null);
    const [token, setToken] = useState(localStorage.getItem('token') || null);
    const [loading, setLoading] = useState(true);

    const fetchCurrentUser = async () => {
        try {
            const response = await api.get('/users/me');
            setUser(response.data);
        } catch (err) {
            console.error("Токен недійсний або термін дії вичерпано");
            logout();
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => {
        if (token) {
            fetchCurrentUser();
        } else {
            setLoading(false);
        }
    }, [token]);

    const login = async (username, password) => {
        const loginData = new FormData();
        loginData.append('username', username);
        loginData.append('password', password);

        const response = await api.post('/auth/login', loginData);

        const newToken = response.data.access_token;

        localStorage.setItem('token', newToken);
        setToken(newToken);
        setUser(response.data.user);
    };

    const logout = () => {
        localStorage.removeItem('token');
        setToken(null);
        setUser(null);
    };

    const register = async (userData) => {
        try {
            await api.post('/auth/register', userData);
            return {success: true}
        } catch (err) {
            throw err;
        }
    }

    const isLoggedIn = !!token

    return (
        <AuthContext.Provider value={{ user, setUser, token, isLoggedIn, loading, login, logout, register }}>
            {!loading && children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => useContext(AuthContext);