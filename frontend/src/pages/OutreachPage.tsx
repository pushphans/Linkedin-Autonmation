import { useEffect, useState } from "react";
import { api } from "../api";
import type { ContactRecord, MessageRecord } from "../api";

export default function OutreachPage() {
  const [contacts, setContacts] = useState<ContactRecord[]>([]);
  const [messages, setMessages] = useState<MessageRecord[]>([]);

  useEffect(() => {
    api.listContacts().then(setContacts).catch(() => {});
    api.listMessages().then(setMessages).catch(() => {});
  }, []);

  return (
    <div>
      <h2>Cold Email</h2>
      <h3>Contacts</h3>
      <ul>
        {contacts.map((c) => (
          <li key={c.id}>
            <span>{c.name}</span>
            <span>{c.email}</span>
            <span>{c.linkedin_url}</span>
          </li>
        ))}
      </ul>
      <h3>Messages</h3>
      <ul>
        {messages.map((m) => (
          <li key={m.id}>
            <span>{m.channel}</span>
            <span>{m.subject}</span>
            <span>{m.to}</span>
            <span>{m.status}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}
