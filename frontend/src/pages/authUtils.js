export const canEdit = (user, ownerId) => {
    if (!user) return false;
    if (user.role === 'admin') return true;
    if (user.id === ownerId) return true;
    return false;
}