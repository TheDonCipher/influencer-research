## 1. Architecture Design

```mermaid
graph TD
    A[User Browser] --> B[React Frontend Application]
    B --> C[Supabase SDK]
    C --> D[Supabase Authentication]
    C --> E[Supabase Database]
    C --> F[Supabase Storage]
    B --> G[AI Analysis Service]
    G --> H[Social Media APIs]
    G --> I[LLM Processing]
    G --> J[Machine Learning Models]

    subgraph "Frontend Layer"
        B
    end

    subgraph "Backend Services"
        C
        G
    end

    subgraph "Data Layer"
        D
        F
    end

    subgraph "External Services"
        H
        I
        J
    end
```

## 2. Technology Description

- Frontend: React@18 + tailwindcss@3 + vite + chart.js + react-query
- Backend: Supabase (Authentication, PostgreSQL, Storage)
- AI Services: Python FastAPI service for ML models and LLM processing
- External APIs: Instagram Basic Display API, YouTube Data API v3, TikTok API, Twitter API v2

## 3. Route Definitions

| Route | Purpose |
|-------|---------|
| / | Landing page with product overview and pricing |
| /dashboard | Main dashboard with overview metrics and recent analyses |
| /analyze | Influencer analysis input form |
| /report/:id | Detailed influencer credibility report |
| /compare | Multi-influencer comparison tool |
| /reports | Historical reports archive |
| /settings | Account settings and API configuration |
| /api/docs | API documentation for developers |

## 4. API Definitions

### 4.1 Core API Endpoints

**Influencer Analysis**
```
POST /api/analyze/influencer
```

Request:
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| handle | string | true | Influencer username/handle |
| platform | string | true | Platform: 'instagram', 'youtube', 'tiktok', 'twitter' |
| context | string | false | Additional context about the analysis purpose |

Response:
| Param Name | Param Type | Description |
|------------|-------------|-------------|
| analysis_id | string | Unique identifier for the analysis |
| status | string | Analysis status: 'pending', 'processing', 'completed', 'failed' |
| created_at | timestamp | Analysis creation timestamp |

**Get Analysis Results**
```
GET /api/analyze/:analysis_id
```

Response:
```json
{
  "analysis_id": "uuid",
  "influencer": {
    "handle": "@example",
    "platform": "instagram",
    "follower_count": 150000
  },
  "scores": {
    "true_engagement": 8.5,
    "audience_sentiment": 7.2,
    "brand_safety": 9.1,
    "niche_credibility": 8.8,
    "overall": 8.4
  },
  "details": {
    "engagement_analysis": {},
    "audience_psychographics": {},
    "content_assessment": {},
    "niche_authority": {}
  }
}
```

**Bulk Analysis**
```
POST /api/analyze/bulk
```

Request:
| Param Name | Param Type | isRequired | Description |
|------------|------------|------------|-------------|
| influencers | array | true | Array of {handle, platform} objects |
| comparison_context | string | false | Context for comparison analysis |

## 5. Server Architecture Diagram

```mermaid
graph TD
    A[Client / Frontend] --> B[API Gateway]
    B --> C[Authentication Service]
    B --> D[Analysis Service]
    D --> E[Social Media Data Fetcher]
    D --> F[ML Processing Engine]
    D --> G[LLM Analysis Service]
    E --> H[(Supabase Database)]
    F --> H
    G --> H
    
    subgraph "Server Layer"
        B
        C
        D
    end
    
    subgraph "Analysis Services"
        E
        F
        G
    end
    
    subgraph "Data Layer"
        H
    end
```

## 6. Data Model

### 6.1 Data Model Definition

```mermaid
erDiagram
    USERS ||--o{ ANALYSES : creates
    ANALYSES ||--|| INFLUENCERS : analyzes
    ANALYSES ||--|| SCORES : contains
    INFLUENCERS ||--o{ SOCIAL_MEDIA_DATA : has
    
    USERS {
        uuid id PK
        string email UK
        string subscription_tier
        integer monthly_quota
        timestamp created_at
        timestamp updated_at
    }
    
    ANALYSES {
        uuid id PK
        uuid user_id FK
        uuid influencer_id FK
        string status
        json scores
        timestamp created_at
        timestamp completed_at
    }
    
    INFLUENCERS {
        uuid id PK
        string handle UK
        string platform UK
        integer follower_count
        json profile_data
        timestamp last_analyzed
    }
    
    SCORES {
        uuid analysis_id PK
        float true_engagement_rate
        float audience_sentiment
        float brand_safety
        float niche_credibility
        float overall_score
        json detailed_metrics
    }
    
    SOCIAL_MEDIA_DATA {
        uuid id PK
        uuid influencer_id FK
        string data_type
        json content_data
        timestamp collected_at
    }
```

### 6.2 Data Definition Language

**Users Table**
```sql
-- create table
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    company_name VARCHAR(255),
    subscription_tier VARCHAR(20) DEFAULT 'basic' CHECK (subscription_tier IN ('basic', 'professional', 'enterprise')),
    monthly_quota INTEGER DEFAULT 5,
    api_key VARCHAR(255) UNIQUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- create index
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_subscription ON users(subscription_tier);
```

**Influencers Table**
```sql
-- create table
CREATE TABLE influencers (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    handle VARCHAR(255) NOT NULL,
    platform VARCHAR(50) NOT NULL,
    follower_count INTEGER,
    profile_data JSONB,
    last_analyzed TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    UNIQUE(handle, platform)
);

-- create index
CREATE INDEX idx_influencers_handle_platform ON influencers(handle, platform);
CREATE INDEX idx_influencers_platform ON influencers(platform);
```

**Analyses Table**
```sql
-- create table
CREATE TABLE analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    influencer_id UUID REFERENCES influencers(id) ON DELETE CASCADE,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    scores JSONB,
    report_data JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    completed_at TIMESTAMP WITH TIME ZONE,
    expires_at TIMESTAMP WITH TIME ZONE DEFAULT NOW() + INTERVAL '30 days'
);

-- create index
CREATE INDEX idx_analyses_user_id ON analyses(user_id);
CREATE INDEX idx_analyses_influencer_id ON analyses(influencer_id);
CREATE INDEX idx_analyses_status ON analyses(status);
CREATE INDEX idx_analyses_created_at ON analyses(created_at DESC);
```

**Access Permissions**
```sql
-- Grant basic read access to anon role
GRANT SELECT ON influencers TO anon;
GRANT SELECT ON analyses TO anon;

-- Grant full access to authenticated role
GRANT ALL PRIVILEGES ON users TO authenticated;
GRANT ALL PRIVILEGES ON influencers TO authenticated;
GRANT ALL PRIVILEGES ON analyses TO authenticated;
```

## 7. AI Processing Pipeline

### 7.1 Four-Pillar Analysis Components

**True Engagement Rate Calculation**
- Bot detection using machine learning models
- Engagement pod identification
- Authentic vs. purchased engagement differentiation
- Time-series analysis for suspicious patterns

**Audience Sentiment & Psychographics**
- Natural language processing of comments and interactions
- Demographic inference from available data
- Psychographic profiling based on content preferences
- Sentiment trend analysis over time

**Brand Safety & Professionalism Assessment**
- Content history scanning for controversial topics
- Language and imagery analysis
- Professional conduct evaluation
- Brand alignment scoring

**Niche Market Credibility Analysis**
- Content expertise depth assessment
- Industry authority measurement
- Peer recognition analysis
- Content quality scoring

### 7.2 Machine Learning Models

- **Engagement Authenticity Model**: Random Forest classifier trained on authentic vs. fake engagement patterns
- **Content Safety Model**: BERT-based text classification for controversial content detection
- **Niche Authority Model**: Graph-based analysis of influencer networks and expertise
- **Audience Quality Model**: Clustering algorithms for audience