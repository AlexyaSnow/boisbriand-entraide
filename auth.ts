import NextAuth from "next-auth";
import Google from "next-auth/providers/google";
import { PrismaAdapter } from "@auth/prisma-adapter";
import { prisma } from "@/src/lib/prisma";

export const { handlers, signIn, signOut, auth } = NextAuth({
  adapter: PrismaAdapter(prisma),
  providers: [Google],
  trustHost: true,
  pages: {
    signIn: "/connexion",
  },
  session: { strategy: "database" },
  callbacks: {
    async signIn({ user, account }) {
      if (!account) return false;

      const existant = await prisma.account.findUnique({
        where: {
          provider_providerAccountId: {
            provider: account.provider,
            providerAccountId: account.providerAccountId,
          },
        },
        select: {
          user: { select: { statutCompte: true } },
        },
      });

      if (existant?.user.statutCompte === "SUSPENDU") {
        return false;
      }

      if (user.email) {
        const connu = await prisma.user.findUnique({
          where: { email: user.email },
          select: { statutCompte: true },
        });

        if (connu?.statutCompte === "SUSPENDU") {
          return false;
        }
      }

      return true;
    },
    session({ session, user }) {
      if (session.user) {
        session.user.id = user.id;
      }
      return session;
    },
  },
});
