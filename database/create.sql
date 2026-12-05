create type user_type as enum ('admin', 'user', 'moderator');
create type uni_cycle as enum ('bachelor', 'master', 'phd');
create type subject_type as enum ('core', 'track', 'elective');
create type page_type as enum ('subject_overview', 'subject_subpage', 'system_page');
create type chart_type as enum ('bar', 'pie', 'line', 'image');
create type media_type as enum ('image', 'document');
create type teacher_type as enum ('lecturer', 'teacher', 'lab');
create type ban_cause as enum ('spam', 'inappropriate_content', 'not_student_anymore', 'vandalism', 'other');
create type moderator_action as enum (
    'ban_user',
    'unban_user',
    'hide_opinion',
    'restore_opinion',
    'delete_page',
    'restore_page',
    'delete_chart',
    'delete_media',
    'change_role'
);
create type moderator_targets as enum ('user', 'opinion', 'page', 'chart', 'media');
create type media_content as enum ( -- kategorie elementow jakie mozna zamiescic
    'literature',
    'lecture',
    'classes',
    'laboratory_classes',
    'seminar',
    'project_classes',
    'retake',
    'exam',
    'wysiwyg_image',
    'chart',
    'other'
);


create table if not exists uni_programs(
    id int primary key generated always as identity,
    name_in_url varchar(64) not null unique,
    program_name varchar(255) not null,
    short_name varchar(16) not null,
    faculty varchar(120) not null,
    program_cycle uni_cycle not null,
    program_description text not null,
    created_at timestamptz not null default now(),
    is_active boolean not null default true
);

create table if not exists semesters(
    id int primary key generated always as identity,
    program_id int not null references uni_programs(id) on delete cascade,
    num_of_semester int not null,
    year int not null,
    cycle uni_cycle not null,
    name varchar(100) not null,
    unique(program_id, num_of_semester)
);

create table if not exists lecturers(
    id int primary key generated always as identity,
    name_in_url varchar(128) not null unique,
    academic_title varchar(64),
    first_name varchar(100) not null,
    last_name varchar(100) not null,
    email_address varchar(255),
    skos_url text,
    office_room varchar(64),
    additional_info text
);

create table if not exists subjects(
    id int primary key generated always as identity,
    name_in_url varchar(128) not null unique,
    semester_id int not null references semesters(id) on delete cascade,
    subject_name varchar(255) not null,
    short_name varchar(32) not null,
    subject_type subject_type not null,
    track_name varchar(120),
    subject_description text,
    subject_ects int,
    subject_hours int not null,
    external_faculty varchar(64),
    is_active boolean not null default true,
    has_exam boolean not null default false
);

create table if not exists subject_lecturers(
    id int primary key generated always as identity,
    subject_id int not null references subjects(id) on delete cascade,
    lecturer_id int not null references lecturers(id) on delete cascade,
    teaching_type teacher_type not null,
    since_when varchar(32),
    unique(subject_id, lecturer_id, teaching_type)
);

--  lista studentow, uzytkownicy ktorzy moga korzystac z forum
create table if not exists eligible_students(
    id int primary key generated always as identity,
    program_id int not null references uni_programs(id) on delete cascade,
    student_email varchar(255) not null,
    check(student_email like '%@student.agh.edu.pl'),
    student_index int unique not null,
    student_name varchar(255) not null,
    student_surname varchar(255) not null,
    start_date date not null,
    end_date date not null,
    check(end_date > start_date),
    access_expiration_date date not null,
    is_active boolean not null default true -- czy moze miec dostep, w razie skreslenia z listy studentow mamy falsz
);

create table if not exists registered_users(
    id int primary key generated always as identity,
    program_id int not null references uni_programs(id),
    student_index int not null unique references eligible_students(student_index),
    valid_email varchar(255) generated always as (student_index::text || '@student.agh.edu.pl') stored unique,
    username varchar(255) unique,
    check(length(username) >= 7),
    first_name varchar(255) not null,
    last_name varchar(255) not null,
    password_hash varchar(255) not null,
    user_type user_type not null default 'user',
    is_verified boolean not null default false,
    is_banned boolean not null default false,
    ban_cause ban_cause,
    ban_details text,
    access_expires_at timestamptz not null,
    created_at timestamptz not null default now(),
    last_login timestamptz
);

create table if not exists moderation_logs(
    id int primary key generated always as identity,
    moderator_id int not null references registered_users(id),
    moderator_action moderator_action not null,
    target_type moderator_targets not null,
    target_id int not null,
    action_details text,
    reason_for_action text,
    action_timestamp timestamptz not null default now()
);

create table if not exists pages(
    id int primary key generated always as identity,
    subject_id int references subjects(id),
    name_in_url varchar(160) not null,
    page_type page_type not null,
    page_title varchar(220) not null,
    current_revision_id int,
    is_locked boolean not null default false,
    is_public boolean not null default false,
    deleted_at timestamptz,
    deleted_by_id int references registered_users(id),
    unique (subject_id, name_in_url)
);

create table if not exists page_versions(
    id int primary key generated always as identity,
    page_id int not null references pages(id) on delete cascade,
    version_number int not null,
    content_format varchar(32) not null,
    content_data jsonb not null,
    content text not null,
    created_at timestamptz not null default now(),
    created_by_id int not null references registered_users(id),
    summary varchar(255), -- opis zmian wprowadzonych w tej wersji
    unique (page_id, version_number)
);

create table if not exists media_files(
    id int primary key generated always as identity,
    subject_id int references subjects(id),
    page_id int references pages(id),
    lecturer_id int references lecturers(id),
    media_type media_type not null,
    category media_content not null,
    subgroup_label varchar(120),
    academic_year varchar(16),
    display_name varchar(255) not null,
    current_version_id int,
    deleted_at timestamptz,
    deleted_by_id int references registered_users(id)
);

create table if not exists media_versions(
    id int primary key generated always as identity,
    media_file_id int not null references media_files(id),
    uploaded_by_id int not null references registered_users(id),
    version_number int not null,
    storage_key varchar(255) not null unique,
    original_filename varchar(255) not null,
    mime_type varchar(120) not null,
    size_bytes bigint not null,
    sha256 char(64) not null,
    created_at timestamptz not null default now(),
    unique (media_file_id, version_number)
);

create table if not exists opinions(
    id int primary key generated always as identity,
    author_id int not null references registered_users(id),
    subject_id int references subjects(id),
    lecturer_id int references lecturers(id),
    semester_id int references semesters(id),
    academic_year varchar(16) not null,
    category varchar(32) not null,
    body text not null, -- tresc opinii
    deleted_at timestamptz,
    deleted_by_id int references registered_users(id),
    created_at timestamptz not null default now(),
    check (subject_id is not null or lecturer_id is not null or semester_id is not null)
);

create table if not exists subject_charts(
    id int primary key generated always as identity,
    subject_id int references subjects(id),
    semester_id int references semesters(id),
    author_id int not null references registered_users(id),
    media_file_id int references media_files(id), -- gdy wykres jest wgrany jako obrazek
    title varchar(200) not null,
    academic_year varchar(16) not null,
    chart_type chart_type not null,
    data jsonb, -- etykiety i serie danych dla wykresow
    deleted_at timestamptz,
    deleted_by_id int references registered_users(id),
    created_at timestamptz not null default now(),
    check (subject_id is not null or semester_id is not null)
);