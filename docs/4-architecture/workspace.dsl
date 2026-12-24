workspace "Volunteer Aid Requests" "C4 model for campus/local humanitarian aid coordination." {

    model {
        requester = person "Requester" "Civilians and military personnel submitting and tracking aid requests."
        volunteer = person "Volunteer" "Volunteers browsing open requests, claiming them with fulfillment details, and marking them fulfilled."
        messengerBot = softwareSystem "Messenger Bot" "External messaging integration delivering notifications to participants." "External System"

        aidSystem = softwareSystem "Volunteer Aid Requests" "Centralizes aid requests, tracks their life cycle, and queues notifications." {
            webApp = container "Web App" "Browser UI for submitting, tracking, browsing, and claiming aid requests." "TypeScript / React"
            api = container "API" "Handles validation, BR-2/BR-3 checks, state transitions, and outbox writes." "Python / FastAPI"
            database = container "Database" "Stores requesters, volunteers, categories, aid requests, join rows, and outbox." "PostgreSQL / SQLite"
            outboxWorker = container "Outbox Worker" "Polls unsent outbox rows and dispatches notifications asynchronously." "Background Worker"
        }

        requester -> webApp "Submits and tracks aid requests" "HTTPS"
        volunteer -> webApp "Browses open requests, claims, and fulfills" "HTTPS"
        webApp -> api "Calls REST API" "HTTPS / JSON"
        api -> database "Reads and writes entities and outbox in transactions" "SQL"
        outboxWorker -> database "Reads pending outbox rows and marks sent_at" "SQL"
        outboxWorker -> messengerBot "Sends notifications" "HTTPS / Bot API"
        messengerBot -> requester "Delivers status updates" "Messenger"
        messengerBot -> volunteer "Delivers new and updated request alerts" "Messenger"
    }

    views {
        systemContext aidSystem "SystemContext" {
            include *
            autoLayout lr
        }

        container aidSystem "Containers" {
            include *
            autoLayout lr
        }

        styles {
            element "Person" {
                shape Person
                background #1f6feb
                color #ffffff
            }
            element "Software System" {
                background #2da44e
                color #ffffff
            }
            element "External System" {
                background #6e7781
                color #ffffff
            }
            element "Container" {
                background #0969da
                color #ffffff
            }
        }
    }
}
