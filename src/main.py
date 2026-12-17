from src.services.project_init_service import ProjectInitServices


def main() -> None:
    # I don't know which works
    init_serv = ProjectInitServices("../settings.properties")
    # init_serv = ProjectInitServices("~/settings.properties")
    # init_serv = ProjectInitServices("/settings.properties")
    init_serv.run()


if __name__ == "__main__":
    main()