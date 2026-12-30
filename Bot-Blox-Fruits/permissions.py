# ============================
# permissions.py — Version PRO
# ============================

from discord.ext import commands
from discord import Member
from config import PERM_ROLES, PROTECTED_ROLES


# ============================
# Récupérer le niveau Perm d’un membre
# ============================
def get_member_perm_level(member: Member) -> int:
    """
    Retourne le niveau de permission (Perm 1 → Perm 11)
    en fonction des rôles du membre.
    """
    if not isinstance(member, Member):
        return 0

    for level, role_name in PERM_ROLES.items():
        if any(r.name == role_name for r in member.roles):
            return level

    return 0


# ============================
# Vérifie si le membre possède un rôle protégé
# ============================
def is_protected(member: Member) -> bool:
    """
    Retourne True si le membre possède un rôle protégé.
    """
    if not isinstance(member, Member):
        return False

    return any(r.name in PROTECTED_ROLES for r in member.roles)


# ============================
# Vérifie si un staff peut agir sur une cible
# ============================
def can_act(staff: Member, target: Member, required_level: int):
    """
    Vérifie toutes les conditions hiérarchiques :
    - Staff ne peut pas agir sur lui-même
    - Impossible d’agir sur un protégé
    - Impossible d’agir sur un Perm 11
    - Staff doit avoir un niveau >= required_level
    - Staff doit avoir un niveau > cible
    """
    if staff.id == target.id:
        return False, "❌ Tu ne peux pas agir sur toi-même."

    if is_protected(target):
        return False, "❌ Impossible d'agir sur un rôle protégé."

    if get_member_perm_level(target) == 11:
        return False, "❌ Impossible d'agir sur un Perm 11."

    staff_level = get_member_perm_level(staff)
    target_level = get_member_perm_level(target)

    if staff_level < required_level:
        return False, f"❌ Tu dois être **Perm {required_level}+** pour utiliser cette commande."

    if staff_level <= target_level:
        return False, "❌ Tu ne peux pas agir sur un membre de même niveau ou supérieur."

    return True, None


# ============================
# Décorateur : Perm X minimum
# ============================
def has_perm(required_level: int):
    """
    Décorateur PRO pour vérifier le niveau Perm.
    """
    async def predicate(ctx: commands.Context):
        if not isinstance(ctx.author, Member):
            await ctx.send("❌ Action impossible.")
            return False

        level = get_member_perm_level(ctx.author)

        if level < required_level:
            await ctx.send(f"❌ Tu dois être **Perm {required_level}+** pour utiliser cette commande.")
            return False

        return True

    return commands.check(predicate)


# ============================
# Décorateur : Perm 11 uniquement
# ============================
def perm_11_only():
    """
    Décorateur PRO pour les commandes réservées aux Perm 11.
    """
    async def predicate(ctx: commands.Context):
        if not isinstance(ctx.author, Member):
            await ctx.send("❌ Action impossible.")
            return False

        if get_member_perm_level(ctx.author) != 11:
            await ctx.send("❌ Cette commande est réservée aux **Perm 11**.")
            return False

        return True

    return commands.check(predicate)
