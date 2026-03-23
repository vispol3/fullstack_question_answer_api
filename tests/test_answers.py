import pytest
from httpx import AsyncClient

@pytest.mark.asyncio
async def test_create_answer_success(client: AsyncClient, user_token, test_user, question_test):
    response = await client.post(f"/questions/{question_test.id}/answers", json={
        "content": "Testing add answer."
    },
    headers = {"Authorization": f"Bearer {user_token}"}
    )

    assert response.status_code == 201
    result = response.json()
    assert result["owner_id"] == test_user.id
    assert result["question_id"] == question_test.id
    assert result["content"] == "Testing add answer."

@pytest.mark.asyncio
async def test_create_answer_unauthorized(client: AsyncClient, question_test):
    response = await client.post(f"/questions/{question_test.id}/answers", json={
        "content": "Testing add answer unauthorized."
    })

    print(response.json())
    assert response.status_code == 401
    assert response.json()["detail"] == "Not authenticated"

@pytest.mark.asyncio
async def test_get_answers_for_question(client: AsyncClient, question_test, answer_test):
    response = await client.get(f"questions/{question_test.id}/answers")

    assert response.status_code == 200
    result = response.json()
    assert result["items"][0]["id"] == answer_test.id
    assert result["items"][0]["question_id"] == question_test.id

@pytest.mark.asyncio
async def test_get_answers_for_question_paginated(client: AsyncClient, question_test, some_answers_test):
    response = await client.get(f"questions/{question_test.id}/answers?limit=3&offset=0")
    assert response.status_code==200
    result = response.json()
    assert len(result["items"])==3
    assert result["total"]==5

@pytest.mark.asyncio
async def test_create_answer_question_not_found(client: AsyncClient, user_token):
    response = await client.post(f"questions/777/answers", 
                                 json={"content": "This question doesn't exist."},
                                 headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_create_answer_empty_content(client: AsyncClient, question_test, user_token):
    response = await client.post(f"questions/{question_test.id}/answers", 
                                 json={"content": ""},
                                 headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code==422

@pytest.mark.asyncio
async def test_update_answer_owner_or_admin(client: AsyncClient, question_test, answer_test, hacker_token, admin_token):
    response_user = await client.patch(f"questions/{question_test.id}/answers/{answer_test.id}",
                                 json={"content": "Test user update answer"},
                                 headers={"Authorization": f"Bearer {hacker_token}"})
    assert response_user.status_code == 200
    assert response_user.json()["content"] == "Test user update answer"

    response_admin = await client.patch(f"questions/{question_test.id}/answers/{answer_test.id}",
                                 json={"content": "Test admin update answer"},
                                 headers={"Authorization": f"Bearer {admin_token}"})
    assert response_admin.status_code == 200
    assert response_admin.json()["content"] == "Test admin update answer"

@pytest.mark.asyncio
async def test_update_answer_not_owner(client: AsyncClient, question_test, answer_test, user_token):
    response = await client.patch(f"questions/{question_test.id}/answers/{answer_test.id}",
                                 json={"content": "Test hacker update answer"},
                                 headers={"Authorization": f"Bearer {user_token}"})
    assert response.status_code==403
    assert response.json()["detail"] == "You are not the owner of this answer!"

@pytest.mark.asyncio
async def test_answer_vote(client: AsyncClient, question_test, answer_test, user_token):
    response_like = await client.post(f"questions/{question_test.id}/answers/{answer_test.id}/vote", 
                                 json={"value": 1},
                                 headers={"Authorization": f"Bearer {user_token}"})
    assert response_like.status_code == 200
    assert response_like.json()["value"] == 1
    response_same_value = await client.post(f"questions/{question_test.id}/answers/{answer_test.id}/vote", 
                                 json={"value": 1},
                                 headers={"Authorization": f"Bearer {user_token}"})
    assert response_same_value.status_code == 200
    assert response_same_value.json()["value"] == 0