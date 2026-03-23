import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_get_questions_empty(client: AsyncClient):
    response = await client.get("/questions/")

    assert response.status_code == 200
    assert response.json()["items"] == []

@pytest.mark.asyncio
async def test_get_questions(client: AsyncClient, question_test):
    response = await client.get("/questions/")

    assert response.status_code == 200
    assert len(response.json()["items"]) == 1

@pytest.mark.asyncio
async def test_get_question_by_id(client: AsyncClient, question_test):
    response = await client.get(f"/questions/{question_test.id}")

    assert response.status_code == 200
    assert response.json()["title"]=="Test Question Title"
    assert response.json()["id"]==1

@pytest.mark.asyncio
async def test_get_question_not_exiting_id(client: AsyncClient):
    response = await client.get("/questions/777")
    assert response.status_code == 404
    assert response.json()["detail"] == "Question with id 777 doesn't exist."

@pytest.mark.asyncio
async def test_get_question_by_tag(client: AsyncClient, question_test, tag_test):
    response = await client.get(f"/questions/tag/{tag_test.name}")

    assert response.status_code == 200
    result = response.json()
    tag_name = [t["name"] for t in result[0]["tags"]]
    assert tag_name[0] == "test"

@pytest.mark.asyncio
async def test_get_question_by_non_existing_tag(client: AsyncClient):
    response = await client.get("/questions/tag/doesnt-exists")

    assert response.status_code==200
    assert response.json() == []


@pytest.mark.asyncio
async def test_create_question(client: AsyncClient, user_token):
    response = await client.post("/questions/", 
                                 json={
                                     "title": "This is test", 
                                     "content": "There are some test content",
                                     },
                                headers = {"Authorization": f"Bearer {user_token}"}
                            )
    
    assert response.status_code == 201
    result = response.json()
    assert result["title"]=="This is test"
    assert "owner_id" in result

@pytest.mark.asyncio
async def test_create_question_unauthorized(client: AsyncClient):
    response = await client.post("/questions/", json={
         "title": "This is test", 
        "content": "There are some test content",
    })
    assert response.status_code==401


@pytest.mark.asyncio
async def test_update_question_owner_and_admin(client: AsyncClient, question_test, user_token, admin_token):
    response_user = await client.patch(f"/questions/{question_test.id}", 
                                  json={"title": "Updated title",},
                                  headers={"Authorization":f"Bearer {user_token}"})
    
    assert response_user.status_code==200
    result_user =response_user.json()
    assert result_user["title"] == "Updated title"
    assert result_user["content"] == "Test Question Content"

    response_admin = await client.patch(f"/questions/{question_test.id}", 
                                  json={"content": "Updated content by admin",},
                                  headers={"Authorization":f"Bearer {admin_token}"})
    
    assert response_admin.status_code==200
    result_admin=response_admin.json()
    assert result_admin["title"] == "Updated title"
    assert result_admin["content"] == "Updated content by admin"

@pytest.mark.asyncio
async def test_update_question_not_owner(client: AsyncClient, question_test, hacker_token):
    response = await client.patch(f"/questions/{question_test.id}", 
                                  json={"title": "Hacker updated title",},
                                  headers={"Authorization": f"Bearer {hacker_token}"})
    
    assert response.status_code==403
    assert response.json()["detail"]=="You are not the owner of this question!"

@pytest.mark.asyncio
async def test_set_vote(client: AsyncClient, question_test, user_token):
    response = await client.post(f"/questions/{question_test.id}/vote", json={"value": 1}, headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code==200
    assert response.json()["value"]==1
    response_double_like = await client.post(f"/questions/{question_test.id}/vote", json={"value": 1}, headers={"Authorization": f"Bearer {user_token}"})
    assert response_double_like.status_code==200
    assert response_double_like.json()["value"]==0
    response_dislike = await client.post(f"/questions/{question_test.id}/vote", json={"value": -1}, headers={"Authorization": f"Bearer {user_token}"})
    assert response_dislike.status_code==200
    assert response_dislike.json()["value"]==-1

@pytest.mark.asyncio
async def test_set_vote_unauthorized(client: AsyncClient, question_test):
    response = await client.post(f"/questions/{question_test.id}/vote", json={"value": 1})

    assert response.status_code == 401

@pytest.mark.asyncio
async def test_create_question_empty_title(client: AsyncClient, user_token):
    response = await client.post("/questions/",
                                 json={"title":"", "content": "Question with no title"},
                                 headers={"Authorization": f"Bearer {user_token}"})
    
    assert response.status_code==422

@pytest.mark.asyncio
async def test_create_question_empty_contetnt(client: AsyncClient, user_token):
    response = await client.post("/questions/",
                                 json={"title":"Question with no content", "content": ""},
                                 headers={"Authorization": f"Bearer {user_token}"})
    
    assert response.status_code==422

@pytest.mark.asyncio
async def test_pagination_limit_offset(client: AsyncClient, some_questions_test):
    response = await client.get("/questions/?limit=3&offset=0")
    assert response.status_code == 200
    assert len(response.json()["items"])==3
    assert response.json()["total"]==5
