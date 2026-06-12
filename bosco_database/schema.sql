--
-- PostgreSQL database dump
--

\restrict EP1mpz2Okl6H2Xo3mWI3HzL82GQh0QXgn9MOf1Vb9ZmyyPEXF9ASzFO0cTSaDW2

-- Dumped from database version 18.3 (Postgres.app)
-- Dumped by pg_dump version 18.3 (Postgres.app)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: contributions; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.contributions (
    id integer NOT NULL,
    member_id integer,
    program_id integer,
    amount numeric(12,2) NOT NULL,
    note character varying(255),
    anonymous boolean NOT NULL,
    status character varying(20) NOT NULL,
    paystack_reference character varying(120),
    paid_at timestamp without time zone,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: contributions_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.contributions_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: contributions_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.contributions_id_seq OWNED BY public.contributions.id;


--
-- Name: dues; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.dues (
    id integer NOT NULL,
    member_id integer NOT NULL,
    period character varying(50) NOT NULL,
    amount numeric(12,2) NOT NULL,
    status character varying(20) NOT NULL,
    paystack_reference character varying(120),
    paid_at timestamp without time zone,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: dues_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.dues_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: dues_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.dues_id_seq OWNED BY public.dues.id;


--
-- Name: events; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.events (
    id integer NOT NULL,
    title character varying(200) NOT NULL,
    event_type character varying(40) NOT NULL,
    description text,
    location character varying(200),
    event_date date,
    created_by integer,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: events_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.events_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: events_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.events_id_seq OWNED BY public.events.id;


--
-- Name: member_posts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.member_posts (
    id integer NOT NULL,
    member_id integer NOT NULL,
    body text NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: member_posts_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.member_posts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: member_posts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.member_posts_id_seq OWNED BY public.member_posts.id;


--
-- Name: members; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.members (
    id integer NOT NULL,
    email character varying(255) NOT NULL,
    password_hash character varying(255) NOT NULL,
    full_name character varying(150) NOT NULL,
    phone character varying(40),
    profession character varying(150),
    company character varying(150),
    location character varying(150),
    bio text,
    photo_filename character varying(255),
    is_admin boolean NOT NULL,
    created_at timestamp without time zone NOT NULL,
    username character varying(80),
    facebook character varying(255),
    tiktok character varying(255),
    linkedin character varying(255),
    instagram character varying(255),
    x_handle character varying(255),
    whatsapp character varying(40),
    removed boolean DEFAULT false NOT NULL,
    removal_reason text,
    removed_at timestamp without time zone
);


--
-- Name: members_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.members_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: members_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.members_id_seq OWNED BY public.members.id;


--
-- Name: removal_proposals; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.removal_proposals (
    id integer NOT NULL,
    target_id integer NOT NULL,
    proposed_by integer NOT NULL,
    reason text NOT NULL,
    status character varying(20) NOT NULL,
    created_at timestamp without time zone NOT NULL,
    executed_at timestamp without time zone
);


--
-- Name: removal_proposals_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.removal_proposals_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: removal_proposals_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.removal_proposals_id_seq OWNED BY public.removal_proposals.id;


--
-- Name: removal_votes; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.removal_votes (
    id integer NOT NULL,
    proposal_id integer NOT NULL,
    admin_id integer NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: removal_votes_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.removal_votes_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: removal_votes_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.removal_votes_id_seq OWNED BY public.removal_votes.id;


--
-- Name: wall_posts; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.wall_posts (
    id integer NOT NULL,
    event_id integer NOT NULL,
    member_id integer NOT NULL,
    body text NOT NULL,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: wall_posts_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.wall_posts_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: wall_posts_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.wall_posts_id_seq OWNED BY public.wall_posts.id;


--
-- Name: welfare_programs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.welfare_programs (
    id integer NOT NULL,
    title character varying(200) NOT NULL,
    description text NOT NULL,
    status character varying(20) NOT NULL,
    target_amount numeric(12,2),
    start_date date,
    created_at timestamp without time zone NOT NULL
);


--
-- Name: welfare_programs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.welfare_programs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: welfare_programs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.welfare_programs_id_seq OWNED BY public.welfare_programs.id;


--
-- Name: contributions id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contributions ALTER COLUMN id SET DEFAULT nextval('public.contributions_id_seq'::regclass);


--
-- Name: dues id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dues ALTER COLUMN id SET DEFAULT nextval('public.dues_id_seq'::regclass);


--
-- Name: events id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events ALTER COLUMN id SET DEFAULT nextval('public.events_id_seq'::regclass);


--
-- Name: member_posts id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.member_posts ALTER COLUMN id SET DEFAULT nextval('public.member_posts_id_seq'::regclass);


--
-- Name: members id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.members ALTER COLUMN id SET DEFAULT nextval('public.members_id_seq'::regclass);


--
-- Name: removal_proposals id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_proposals ALTER COLUMN id SET DEFAULT nextval('public.removal_proposals_id_seq'::regclass);


--
-- Name: removal_votes id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_votes ALTER COLUMN id SET DEFAULT nextval('public.removal_votes_id_seq'::regclass);


--
-- Name: wall_posts id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.wall_posts ALTER COLUMN id SET DEFAULT nextval('public.wall_posts_id_seq'::regclass);


--
-- Name: welfare_programs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.welfare_programs ALTER COLUMN id SET DEFAULT nextval('public.welfare_programs_id_seq'::regclass);


--
-- Name: contributions contributions_paystack_reference_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contributions
    ADD CONSTRAINT contributions_paystack_reference_key UNIQUE (paystack_reference);


--
-- Name: contributions contributions_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contributions
    ADD CONSTRAINT contributions_pkey PRIMARY KEY (id);


--
-- Name: dues dues_paystack_reference_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dues
    ADD CONSTRAINT dues_paystack_reference_key UNIQUE (paystack_reference);


--
-- Name: dues dues_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dues
    ADD CONSTRAINT dues_pkey PRIMARY KEY (id);


--
-- Name: events events_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events
    ADD CONSTRAINT events_pkey PRIMARY KEY (id);


--
-- Name: member_posts member_posts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.member_posts
    ADD CONSTRAINT member_posts_pkey PRIMARY KEY (id);


--
-- Name: members members_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.members
    ADD CONSTRAINT members_pkey PRIMARY KEY (id);


--
-- Name: removal_proposals removal_proposals_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_proposals
    ADD CONSTRAINT removal_proposals_pkey PRIMARY KEY (id);


--
-- Name: removal_votes removal_votes_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_votes
    ADD CONSTRAINT removal_votes_pkey PRIMARY KEY (id);


--
-- Name: removal_votes uq_vote_per_admin; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_votes
    ADD CONSTRAINT uq_vote_per_admin UNIQUE (proposal_id, admin_id);


--
-- Name: wall_posts wall_posts_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.wall_posts
    ADD CONSTRAINT wall_posts_pkey PRIMARY KEY (id);


--
-- Name: welfare_programs welfare_programs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.welfare_programs
    ADD CONSTRAINT welfare_programs_pkey PRIMARY KEY (id);


--
-- Name: ix_members_email; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_members_email ON public.members USING btree (email);


--
-- Name: ix_members_phone; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_members_phone ON public.members USING btree (phone);


--
-- Name: ix_members_removed; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_members_removed ON public.members USING btree (removed);


--
-- Name: ix_members_username_unique; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_members_username_unique ON public.members USING btree (username) WHERE (username IS NOT NULL);


--
-- Name: ix_removal_proposals_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_removal_proposals_status ON public.removal_proposals USING btree (status);


--
-- Name: ix_welfare_programs_status; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_welfare_programs_status ON public.welfare_programs USING btree (status);


--
-- Name: contributions contributions_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contributions
    ADD CONSTRAINT contributions_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(id);


--
-- Name: contributions contributions_program_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.contributions
    ADD CONSTRAINT contributions_program_id_fkey FOREIGN KEY (program_id) REFERENCES public.welfare_programs(id);


--
-- Name: dues dues_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.dues
    ADD CONSTRAINT dues_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(id);


--
-- Name: events events_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.events
    ADD CONSTRAINT events_created_by_fkey FOREIGN KEY (created_by) REFERENCES public.members(id);


--
-- Name: member_posts member_posts_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.member_posts
    ADD CONSTRAINT member_posts_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(id);


--
-- Name: removal_proposals removal_proposals_proposed_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_proposals
    ADD CONSTRAINT removal_proposals_proposed_by_fkey FOREIGN KEY (proposed_by) REFERENCES public.members(id);


--
-- Name: removal_proposals removal_proposals_target_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_proposals
    ADD CONSTRAINT removal_proposals_target_id_fkey FOREIGN KEY (target_id) REFERENCES public.members(id);


--
-- Name: removal_votes removal_votes_admin_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_votes
    ADD CONSTRAINT removal_votes_admin_id_fkey FOREIGN KEY (admin_id) REFERENCES public.members(id);


--
-- Name: removal_votes removal_votes_proposal_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.removal_votes
    ADD CONSTRAINT removal_votes_proposal_id_fkey FOREIGN KEY (proposal_id) REFERENCES public.removal_proposals(id);


--
-- Name: wall_posts wall_posts_event_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.wall_posts
    ADD CONSTRAINT wall_posts_event_id_fkey FOREIGN KEY (event_id) REFERENCES public.events(id);


--
-- Name: wall_posts wall_posts_member_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.wall_posts
    ADD CONSTRAINT wall_posts_member_id_fkey FOREIGN KEY (member_id) REFERENCES public.members(id);


--
-- PostgreSQL database dump complete
--

\unrestrict EP1mpz2Okl6H2Xo3mWI3HzL82GQh0QXgn9MOf1Vb9ZmyyPEXF9ASzFO0cTSaDW2

