import type { ArtifactKind } from "@/components/artifact";
import type { VisibilityType } from "@/components/visibility-selector";
import { generateUUID } from "@/lib/utils";
import type {
  Chat,
  DBMessage,
  Document,
  Suggestion,
  Stream,
  User,
  Vote,
} from "./schema";

type UserRow = User;
type ChatRow = Chat;
type MessageRow = DBMessage;
type VoteRow = Vote;
type DocumentRow = Document;
type SuggestionRow = Suggestion;
type StreamRow = Stream;

const userStore = new Map<string, UserRow>();
const chatStore = new Map<string, ChatRow>();
const messageStore = new Map<string, MessageRow>();
const voteStore = new Map<string, VoteRow>();
const documentStore = new Map<string, DocumentRow>();
const suggestionStore = new Map<string, SuggestionRow>();
const streamStore = new Map<string, StreamRow>();

function getVoteKey(chatId: string, messageId: string): string {
  return `${chatId}:${messageId}`;
}

export async function getUser(email: string): Promise<UserRow[]> {
  const users: UserRow[] = [];
  for (const user of userStore.values()) {
    if (user.email === email) {
      users.push(user);
    }
  }
  return users;
}

export async function createUser(email: string, password: string) {
  const id = generateUUID();
  const newUser: UserRow = { id, email, password };
  userStore.set(id, newUser);
  return { id, email };
}

export async function createGuestUser() {
  const email = `guest-${Date.now()}`;
  const password = generateUUID();
  const id = generateUUID();
  const newUser: UserRow = { id, email, password };
  userStore.set(id, newUser);
  return { id, email };
}

export async function saveChat({
  id,
  userId,
  title,
  visibility,
}: {
  id: string;
  userId: string;
  title: string;
  visibility: VisibilityType;
}) {
  const newChat: ChatRow = {
    id,
    createdAt: new Date(),
    userId,
    title,
    visibility,
  };
  chatStore.set(id, newChat);
}

export async function deleteChatById({ id }: { id: string }) {
  for (const [key, vote] of voteStore.entries()) {
    if (vote.chatId === id) {
      voteStore.delete(key);
    }
  }

  for (const [key, message] of messageStore.entries()) {
    if (message.chatId === id) {
      messageStore.delete(key);
    }
  }

  for (const [key, streamRow] of streamStore.entries()) {
    if (streamRow.chatId === id) {
      streamStore.delete(key);
    }
  }

  const deletedChat = chatStore.get(id);
  chatStore.delete(id);
  return deletedChat ?? null;
}

export async function deleteAllChatsByUserId({ userId }: { userId: string }) {
  const userChatIds: string[] = [];
  for (const [id, chat] of chatStore.entries()) {
    if (chat.userId === userId) {
      userChatIds.push(id);
    }
  }

  if (userChatIds.length === 0) {
    return { deletedCount: 0 };
  }

  for (const [key, vote] of voteStore.entries()) {
    if (userChatIds.includes(vote.chatId)) {
      voteStore.delete(key);
    }
  }

  for (const [key, message] of messageStore.entries()) {
    if (userChatIds.includes(message.chatId)) {
      messageStore.delete(key);
    }
  }

  for (const [key, streamRow] of streamStore.entries()) {
    if (userChatIds.includes(streamRow.chatId)) {
      streamStore.delete(key);
    }
  }

  let deletedCount = 0;
  for (const id of userChatIds) {
    if (chatStore.delete(id)) {
      deletedCount++;
    }
  }

  return { deletedCount };
}

export async function getChatsByUserId({
  id,
  limit,
  startingAfter,
  endingBefore,
}: {
  id: string;
  limit: number;
  startingAfter: string | null;
  endingBefore: string | null;
}) {
  let chats: ChatRow[] = [];

  for (const chat of chatStore.values()) {
    if (chat.userId === id) {
      chats.push(chat);
    }
  }

  chats.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());

  if (startingAfter) {
    const startingChat = chatStore.get(startingAfter);
    if (!startingChat) {
      throw new Error(`Chat with id ${startingAfter} not found`);
    }
    chats = chats.filter((c) => c.createdAt > startingChat.createdAt);
  } else if (endingBefore) {
    const endingChat = chatStore.get(endingBefore);
    if (!endingChat) {
      throw new Error(`Chat with id ${endingBefore} not found`);
    }
    chats = chats.filter((c) => c.createdAt < endingChat.createdAt);
  }

  const hasMore = chats.length > limit;
  const resultChats = hasMore ? chats.slice(0, limit) : chats;

  return {
    chats: resultChats,
    hasMore,
  };
}

export async function getChatById({ id }: { id: string }) {
  return chatStore.get(id) ?? null;
}

export async function saveMessages({ messages }: { messages: MessageRow[] }) {
  for (const message of messages) {
    messageStore.set(message.id, message);
  }
}

export async function updateMessage({
  id,
  parts,
}: {
  id: string;
  parts: MessageRow["parts"];
}) {
  const message = messageStore.get(id);
  if (message) {
    messageStore.set(id, { ...message, parts });
  }
}

export async function getMessagesByChatId({ id }: { id: string }) {
  const messages: MessageRow[] = [];
  for (const message of messageStore.values()) {
    if (message.chatId === id) {
      messages.push(message);
    }
  }
  messages.sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime());
  return messages;
}

export async function getMessageById({ id }: { id: string }) {
  const message = messageStore.get(id);
  return message ? [message] : [];
}

export async function voteMessage({
  chatId,
  messageId,
  type,
}: {
  chatId: string;
  messageId: string;
  type: "up" | "down";
}) {
  const key = getVoteKey(chatId, messageId);
  const existingVote = voteStore.get(key);

  if (existingVote) {
    voteStore.set(key, {
      ...existingVote,
      isUpvoted: type === "up",
    });
  } else {
    const newVote: VoteRow = {
      chatId,
      messageId,
      isUpvoted: type === "up",
    };
    voteStore.set(key, newVote);
  }
}

export async function getVotesByChatId({ id }: { id: string }) {
  const votes: VoteRow[] = [];
  for (const vote of voteStore.values()) {
    if (vote.chatId === id) {
      votes.push(vote);
    }
  }
  return votes;
}

export async function saveDocument({
  id,
  title,
  kind,
  content,
  userId,
}: {
  id: string;
  title: string;
  kind: ArtifactKind;
  content: string;
  userId: string;
}) {
  const newDocument: DocumentRow = {
    id,
    createdAt: new Date(),
    title,
    kind,
    content,
    userId,
  };
  documentStore.set(`${id}-${newDocument.createdAt.getTime()}`, newDocument);
  return [newDocument];
}

export async function getDocumentsById({ id }: { id: string }) {
  const documents: DocumentRow[] = [];
  for (const document of documentStore.values()) {
    if (document.id === id) {
      documents.push(document);
    }
  }
  documents.sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime());
  return documents;
}

export async function getDocumentById({ id }: { id: string }) {
  const documents: DocumentRow[] = [];
  for (const document of documentStore.values()) {
    if (document.id === id) {
      documents.push(document);
    }
  }
  documents.sort((a, b) => b.createdAt.getTime() - a.createdAt.getTime());
  return documents[0] ?? null;
}

export async function deleteDocumentsByIdAfterTimestamp({
  id,
  timestamp,
}: {
  id: string;
  timestamp: Date;
}) {
  for (const [key, suggestion] of suggestionStore.entries()) {
    if (
      suggestion.documentId === id &&
      suggestion.documentCreatedAt > timestamp
    ) {
      suggestionStore.delete(key);
    }
  }

  const deletedDocs: DocumentRow[] = [];
  const keysToDelete: string[] = [];

  for (const [key, document] of documentStore.entries()) {
    if (document.id === id && document.createdAt > timestamp) {
      deletedDocs.push(document);
      keysToDelete.push(key);
    }
  }

  for (const key of keysToDelete) {
    documentStore.delete(key);
  }

  return deletedDocs;
}

export async function saveSuggestions({
  suggestions,
}: {
  suggestions: SuggestionRow[];
}) {
  for (const suggestion of suggestions) {
    suggestionStore.set(suggestion.id, suggestion);
  }
}

export async function getSuggestionsByDocumentId({
  documentId,
}: {
  documentId: string;
}) {
  const suggestions: SuggestionRow[] = [];
  for (const suggestion of suggestionStore.values()) {
    if (suggestion.documentId === documentId) {
      suggestions.push(suggestion);
    }
  }
  return suggestions;
}

export async function deleteMessagesByChatIdAfterTimestamp({
  chatId,
  timestamp,
}: {
  chatId: string;
  timestamp: Date;
}) {
  const messageIds: string[] = [];
  const keysToDelete: string[] = [];

  for (const [key, message] of messageStore.entries()) {
    if (message.chatId === chatId && message.createdAt >= timestamp) {
      messageIds.push(message.id);
      keysToDelete.push(key);
    }
  }

  if (messageIds.length > 0) {
    for (const [key, vote] of voteStore.entries()) {
      if (vote.chatId === chatId && messageIds.includes(vote.messageId)) {
        voteStore.delete(key);
      }
    }

    for (const key of keysToDelete) {
      messageStore.delete(key);
    }

    return messageIds;
  }

  return [];
}

export async function updateChatVisibilityById({
  chatId,
  visibility,
}: {
  chatId: string;
  visibility: "private" | "public";
}) {
  const chat = chatStore.get(chatId);
  if (chat) {
    chatStore.set(chatId, { ...chat, visibility });
  }
}

export async function updateChatTitleById({
  chatId,
  title,
}: {
  chatId: string;
  title: string;
}) {
  const chat = chatStore.get(chatId);
  if (chat) {
    chatStore.set(chatId, { ...chat, title });
  }
}

export async function getMessageCountByUserId({
  id,
  differenceInHours,
}: {
  id: string;
  differenceInHours: number;
}) {
  const cutoffTime = new Date(Date.now() - differenceInHours * 60 * 60 * 1000);
  let count = 0;

  for (const message of messageStore.values()) {
    const chat = chatStore.get(message.chatId);
    if (
      chat &&
      chat.userId === id &&
      message.createdAt >= cutoffTime &&
      message.role === "user"
    ) {
      count++;
    }
  }

  return count;
}

export async function createStreamId({
  streamId,
  chatId,
}: {
  streamId: string;
  chatId: string;
}) {
  const newStream: StreamRow = {
    id: streamId,
    chatId,
    createdAt: new Date(),
  };
  streamStore.set(streamId, newStream);
}

export async function getStreamIdsByChatId({ chatId }: { chatId: string }) {
  const streams: StreamRow[] = [];
  for (const streamRow of streamStore.values()) {
    if (streamRow.chatId === chatId) {
      streams.push(streamRow);
    }
  }
  streams.sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime());
  return streams.map((s) => s.id);
}

export function clearAllData() {
  userStore.clear();
  chatStore.clear();
  messageStore.clear();
  voteStore.clear();
  documentStore.clear();
  suggestionStore.clear();
  streamStore.clear();
}
